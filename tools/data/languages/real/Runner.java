// Každou úlohu z <work>/jobs/<n> přeloží zvlášť a spustí její testy. V kontejneru platí výchozí cesty.
import module java.base;
import module java.compiler;
import java.lang.reflect.Modifier;
import javax.tools.ToolProvider;

public class Runner {
    static final Path WORK = Path.of(System.getProperty("work", "/work")), TMP = Path.of(System.getProperty("tmp", "/tmp")), 
        LOG = WORK.resolve("results.jsonl"), PROGRESS = WORK.resolve("progress.txt");
    static final Path OUT = TMP.resolve("out"), SHIM = TMP.resolve("shim");

    public static void main(String[] args) throws Exception {
        var skip = new HashSet<Integer>();
        var done = new HashSet<String>();
        String started = null;
        for (var line : Files.exists(PROGRESS) ? Files.readAllLines(PROGRESS) : List.<String>of()) {
            var words = line.split(" ");
            if (words[0].equals("skip")) skip.add(Integer.parseInt(words[1]));
            if (words[0].equals("start")) started = words[1] + " " + words[2];
            if (words[0].equals("done")) { done.add(words[1] + " " + words[2]); started = null; }
        }
        if (started != null && !done.contains(started)) {   // minulý běh na tomhle testu spadl
            var words = started.split(" ");
            record(Integer.parseInt(words[0]), Integer.parseInt(words[1]), "\"status\":\"crash\",\"error\":\"proces spadl\"");
            append(PROGRESS, "done " + started + "\nskip " + words[0]);
            skip.add(Integer.parseInt(words[0]));
        }

        var count = Integer.parseInt(Files.readString(WORK.resolve("count")).trim());
        var cases = new ArrayList<List<String>>();
        for (int j = 0; j < count; j++) cases.add(Files.readAllLines(WORK.resolve("jobs/" + j + "/cases")));
        var pending = IntStream.range(0, count).filter(j -> !skip.contains(j)
            && IntStream.range(0, cases.get(j).size() - 1).anyMatch(c -> !done.contains(j + " " + c))).boxed().toList();
        var errors = new ConcurrentHashMap<Integer, String>();
        pending.parallelStream().forEach(j -> {
            var error = compile(j);
            if (error != null) errors.put(j, error);
        });

        for (int j : pending) {
            if (errors.containsKey(j)) {
                append(LOG, "{\"job\":" + j + ",\"compile\":" + json(errors.get(j), 0) + "}");
                append(PROGRESS, "skip " + j);
                continue;
            }
            var kind = cases.get(j).get(0);
            for (int c = 0; c < cases.get(j).size() - 1; c++) {
                if (done.contains(j + " " + c)) continue;
                append(PROGRESS, "start " + j + " " + c);
                var result = kind.equals("compile") ? "\"status\":\"ok\"" : test(j, c, kind);
                record(j, c, result == null ? "\"status\":\"timeout\"" : result);
                append(PROGRESS, "done " + j + " " + c);
                if (result == null) {   // zaseknuté vlákno nejde ukončit, proto celý proces
                    append(PROGRESS, "skip " + j);
                    System.exit(3);
                }
            }
        }
        System.exit(0);
    }

    static void append(Path path, String line) throws IOException {
        Files.writeString(path, line + "\n", StandardOpenOption.CREATE, StandardOpenOption.APPEND);
    }

    static void record(int job, int test, String fields) throws IOException {
        append(LOG, "{\"job\":" + job + ",\"case\":" + test + "," + fields + "}");
    }

    static String compile(int job) {
        var compiler = ToolProvider.getSystemJavaCompiler();
        var diagnostics = new DiagnosticCollector<JavaFileObject>();
        var source = WORK.resolve("jobs/" + job + "/Q.java");
        try (var files = compiler.getStandardFileManager(diagnostics, Locale.ROOT, StandardCharsets.UTF_8)) {
            var options = List.of("-d", OUT.resolve("" + job).toString(), "-cp", SHIM.toString(), "-proc:none");
            if (compiler.getTask(null, files, diagnostics, options, null, files.getJavaFileObjects(source)).call()) return null;
            var lines = Files.readAllLines(source);
            return diagnostics.getDiagnostics().stream().filter(d -> d.getKind() == Diagnostic.Kind.ERROR).limit(5).map(d -> {
                var at = (int) d.getLineNumber();
                var text = at > 0 && at <= lines.size() ? "  « " + lines.get(at - 1).trim() + " »" : "";
                return d.getMessage(Locale.ROOT) + text;
            }).collect(Collectors.joining("\n"));
        } catch (Exception e) {
            return e.toString();
        }
    }

    // Null = časový limit.
    static String test(int job, int number, String kind) throws Exception {
        var input = Files.readAllBytes(WORK.resolve("jobs/" + job + "/in_" + number));
        var bytes = new ByteArrayOutputStream() {
            @Override public synchronized void write(byte[] b, int off, int len) {
                if (size() > 100_000) throw new IllegalStateException("výstup je příliš dlouhý");
                super.write(b, off, len);
            }
        };
        var out = new PrintStream(bytes, true, StandardCharsets.UTF_8);
        var console = System.out;
        var value = new String[] {"null"};
        var failure = new Throwable[1];
        // nový zavaděč pro každý test = nové statické proměnné i vstup
        var loader = new URLClassLoader(new URL[] {OUT.resolve("" + job).toUri().toURL(), SHIM.toUri().toURL()},
            ClassLoader.getPlatformClassLoader());
        loader.setDefaultAssertionStatus(true);
        System.setIn(new ByteArrayInputStream(input));
        System.setOut(out);
        var thread = Thread.ofPlatform().daemon().unstarted(() -> {
            try {
                var type = loader.loadClass("Q");
                var constructor = type.getDeclaredConstructor();
                constructor.setAccessible(true);
                var method = kind.equals("program") ? main(type) : type.getDeclaredMethod("__t" + number);
                method.setAccessible(true);
                Object self = null;
                if (!Modifier.isStatic(method.getModifiers())) {
                    var owner = method.getDeclaringClass().getDeclaredConstructor();
                    owner.setAccessible(true);
                    self = owner.newInstance();
                }
                var result = method.getParameterCount() == 0 ? method.invoke(self) : method.invoke(self, (Object) new String[0]);
                value[0] = json(result, 0);
            } catch (Throwable e) {
                failure[0] = e;
            }
        });
        thread.start();
        thread.join(3000);
        System.setOut(console);
        if (thread.isAlive()) return null;
        loader.close();
        var said = ",\"stdout\":" + json(bytes.toString(StandardCharsets.UTF_8).replace(System.lineSeparator(), "\n"), 0);
        var error = failure[0];
        if (error == null) return "\"status\":\"ok\",\"value\":" + value[0] + said;
        while (error instanceof InvocationTargetException || error instanceof ExceptionInInitializerError) error = error.getCause();
        return "\"status\":\"error\",\"error\":" + json(error.getClass().getSimpleName() + ": " + error.getMessage(), 0) + said;
    }

    static Method main(Class<?> type) throws NoSuchMethodException {
        var types = new ArrayList<Class<?>>(List.of(type));
        types.addAll(List.of(type.getDeclaredClasses()));
        for (var owner : types)
            for (var method : owner.getDeclaredMethods())
                if (method.getName().equals("main")) return method;
        throw new NoSuchMethodException("chybí main");
    }

    static String json(Object v, int depth) throws IllegalStateException {
        if (depth > 32) throw new IllegalStateException("výsledek je příliš hluboký");
        if (v == null) return "null";
        if (v instanceof Boolean) return v.toString();
        if (v instanceof Double || v instanceof Float)
            return Double.isFinite(((Number) v).doubleValue()) ? v.toString() : "\"" + v + "\"";
        if (v instanceof Number) return v.toString();
        if (v instanceof CharSequence || v instanceof Character) {
            var out = new StringBuilder("\"");
            for (char c : v.toString().toCharArray()) {
                if (c == '"' || c == '\\') out.append('\\').append(c);
                else if (c < 32) out.append(String.format("\\u%04x", (int) c));
                else out.append(c);
            }
            return out.append('"').toString();
        }
        if (v instanceof Enum<?> e) return "" + e.ordinal();
        if (v instanceof Optional<?> o) return json(o.orElse(null), depth + 1);
        if (v.getClass().isArray())
            return IntStream.range(0, java.lang.reflect.Array.getLength(v))
                .mapToObj(i -> json(java.lang.reflect.Array.get(v, i), depth + 1)).collect(Collectors.joining(",", "[", "]"));
        if (v instanceof Map<?, ?> map)
            return map.entrySet().stream().map(e -> json(String.valueOf(e.getKey()), 0) + ":" + json(e.getValue(), depth + 1))
                .collect(Collectors.joining(",", "{", "}"));
        if (v instanceof Iterable<?> list) {
            var items = new StringJoiner(",", "[", "]");
            for (var item : list) items.add(json(item, depth + 1));
            return items.toString();
        }
        var members = new StringJoiner(",", "{", "}");
        try {
            for (var field : v.getClass().getDeclaredFields()) {
                if (Modifier.isStatic(field.getModifiers()) || field.isSynthetic()) continue;
                field.setAccessible(true);
                members.add(json(field.getName(), 0) + ":" + json(field.get(v), depth + 1));
            }
        } catch (IllegalAccessException e) {
            throw new IllegalStateException(e);
        }
        return members.toString();
    }
}
