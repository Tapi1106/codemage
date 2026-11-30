#include "helpers.hpp"

using namespace test;

TEST_CASE("a familiar keeps its C++ state and runs its virtual destructor") {
    auto program = compileOk(R"(
int total = 0;
class Owl : public Familiar {
    int calls = 0;
public:
    void update(World& world) override { print(++calls + total++); }
    ~Owl() { print(99); }
};
void cast(World& world) { world.summon(new Owl()); }
)");
    CHECK(countStatements(program) == 5);
    RunLimits limits;
    limits.keepFamiliar = true;
    MockHost host;
    auto result = run(program, "cast", {Value::object("World", 1)}, host, limits);
    REQUIRE(result.ok());
    REQUIRE(static_cast<bool>(result.familiar));
    program = {};
    CHECK(result.familiar->update(host).output == "1\n");
    CHECK(result.familiar->update(host).output == "3\n");
    const auto expired = result.familiar->finish(host);
    CHECK(expired.output == "99\n");
    CHECK(expired.leakedBlocks == 0);
    CHECK_FALSE(result.familiar->update(host).ok());
}

TEST_CASE("a familiar update has a fresh bounded instruction budget") {
    auto program = compileOk(R"(
class Owl : public Familiar {
public:
    void update(World& world) override { for (;;) {} }
};
void cast(World& world) { world.summon(new Owl()); }
)");
    MockHost host;
    RunLimits limits;
    limits.keepFamiliar = true;
    const auto cast = run(program, "cast", {Value::object("World", 1)}, host, limits);
    REQUIRE(static_cast<bool>(cast.familiar));
    CHECK(cast.familiar->update(host).error == RuntimeErrorKind::StepLimit);
    CHECK_FALSE(cast.familiar->update(host).ok());
}

TEST_CASE("a familiar transfers a single heap object and preview does not retain it") {
    auto program = compileOk(R"(
class Owl : public Familiar {
public:
    void update(World& world) override {}
};
void cast(World& world) { world.summon(new Owl()); }
void invalid(World& world) { Owl owl; world.summon(&owl); }
void duplicate(World& world) { Owl* owl = new Owl(); world.summon(owl); world.summon(owl); }
void alreadyOwned(World& world) { Owl* owl = new Owl(); world.summon(owl); delete owl; }
)");
    MockHost host;
    auto world = Value::object("World", 1);
    auto preview = run(program, "cast", {world}, host);
    CHECK(preview.ok());
    CHECK_FALSE(static_cast<bool>(preview.familiar));
    CHECK(preview.leakedBlocks == 0);
    RunLimits limits;
    limits.keepFamiliar = true;
    CHECK(run(program, "invalid", {world}, host, limits).error == RuntimeErrorKind::HostFailure);
    CHECK(run(program, "duplicate", {world}, host, limits).error == RuntimeErrorKind::HostFailure);
    CHECK(run(program, "alreadyOwned", {world}, host, limits).error == RuntimeErrorKind::Segfault);
}
