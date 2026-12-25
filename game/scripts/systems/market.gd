class_name Market
extends RefCounted
## Obchodníci ve městech (D-273): co kdo prodává, za kolik a jakou má právě výhodnou nabídku.
## Čím dál ve hře město leží, tím silnější a dražší výstroj vede. Nejsilnější kusy je vidět hned, ale obchodník
## je prodá až tomu, kdo v příběhu došel dost daleko. Nabídka se mění po ROTATION sekundách hraní.

const STORY_VENDORS := ["merchant", "trader"]      ## obchodníci z příběhu (Vesnice, Bažina) mají stálou nabídku
const PREFIX := "shop_"
const ROTATION := 1200.0
const BASE := {"wand": 32, "armor": 25, "helmet": 18, "gloves": 16, "boots": 16, "amulet": 22, "ring": 18}
const STORY_STOCK := ["wand", "armor", "helmet", "gloves", "boots", "amulet", "ring"]
const WORTH := {"common": 0.6, "uncommon": 1.0, "rare": 3.0, "epic": 8.0, "legendary": 20.0, "mythic": 45.0}
## Kolikátou oblast musí mít hráč hotovou, aby mu danou úroveň prodali.
const NEEDS := {"epic": 4, "legendary": 7, "mythic": 11}
const MARKUP := {4: 1.0, 7: 1.15, 11: 1.3}          ## velká města: Město Funkcí, Citadela, Hlavičkové město
const POTION_LIMIT := 5

## Druhy obchodníků: jméno, podoba, co vykupují nejlíp a co řeknou.
const KINDS := {
	"armorer": {"cs": "Zbrojíř", "en": "Armourer", "sprite": "vendor_armorer", "buys": ["armor", "helmet"], "rate": 0.55,
		"hello_cs": "Dobrá zbroj se pozná podle toho, že si ji můžeš druhý den obléct znovu.", "hello_en": "You know good armour by being able to put it on again the next day.",
		"deal_cs": "Kup jeden kus a na další máš slevu 25 %.", "deal_en": "Buy one piece and the next ones are 25% off."},
	"wandmaker": {"cs": "Hůlkař", "en": "Wandmaker", "sprite": "vendor_wands", "buys": ["wand"], "rate": 0.55,
		"hello_cs": "Neber si první hůlku, která ti padne do ruky. Ber tu druhou, ta je dražší.", "hello_en": "Don't take the first wand that fits your hand. Take the second one, it costs more.",
		"deal_cs": "Kousek dne: vzácná hůlka se slevou 20 %. Mám jen jednu.", "deal_en": "Piece of the day: a rare wand at 20% off. I only have one."},
	"jeweler": {"cs": "Klenotník", "en": "Jeweller", "sprite": "vendor_jewels", "buys": ["ring", "amulet"], "rate": 0.6,
		"hello_cs": "Prsten vybíráš ty. Amulet si vybere tebe. Platíš v obou případech ty.", "hello_en": "You choose the ring. The amulet chooses you. Either way, you pay.",
		"deal_cs": "Za staré prsteny a amulety dávám nejvíc ze všech.", "deal_en": "Nobody pays more than I do for old rings and amulets."},
	"cobbler": {"cs": "Švec a rukavičkář", "en": "Cobbler and Glover", "sprite": "town_porter", "buys": ["boots", "gloves"], "rate": 0.55,
		"hello_cs": "Na nohou stojí celý mág. A rukavice, ty zase drží hůlku.", "hello_en": "The whole mage stands on his feet. And it's gloves that hold the wand.",
		"deal_cs": "Boty a rukavice dohromady o 30 % levněji.", "deal_en": "Boots and gloves together for 30% less."},
	"alchemist": {"cs": "Alchymistka", "en": "Alchemist", "sprite": "vendor_alchemist", "buys": [], "rate": 0.0,
		"hello_cs": "Červený na rány, modrý na manu. Zelený není na prodej, ten jen tak bublá.", "hello_en": "Red for wounds, blue for mana. The green one isn't for sale, it just bubbles.",
		"deal_cs": "Tři lektvary za cenu dvou.", "deal_en": "Three potions for the price of two."},
	"bookseller": {"cs": "Knihkupkyně", "en": "Bookseller", "sprite": "npc_ada", "buys": [], "rate": 0.0,
		"hello_cs": "Kdo čte, ten ví. A kdo neví, tomu prodám runu nápovědy.", "hello_en": "Those who read, know. And those who don't can buy a hint rune.",
		"deal_cs": "Tři runy nápovědy o 25 % levněji.", "deal_en": "Three hint runes for 25% less."},
	"miner": {"cs": "Rudokop", "en": "Ore Trader", "sprite": "vendor_miner", "buys": [], "rate": 0.0,
		"hello_cs": "Cena rudy skáče jako koza. Dneska je taková, jaká je.", "hello_en": "The price of ore jumps like a goat. Today it is what it is.",
		"deal_cs": "Rudu prodávám i vykupuju. Cena se každou chvíli mění.", "deal_en": "I sell ore and buy it, too. The price keeps changing."},
	"junk": {"cs": "Vetešník", "en": "Junk Dealer", "sprite": "town_old", "buys": STORY_STOCK, "rate": 0.4,
		"hello_cs": "Všechno je tu skoro nové. Teda skoro.", "hello_en": "Everything here is almost new. Well, almost.",
		"deal_cs": "Zajíc v pytli: levně, ale dopředu nevíš, co v něm je.", "deal_en": "A pig in a poke: cheap, but you don't know what's inside."},
	"smuggler": {"cs": "Překupník", "en": "Smuggler", "sprite": "vendor_smuggler", "buys": STORY_STOCK, "rate": 0.45,
		"hello_cs": "Pst. Neviděl jsi mě. Ale moje zboží si prohlédni pořádně.", "hello_en": "Shh. You haven't seen me. But do have a good look at my goods.",
		"deal_cs": "Mám silnější kusy než ostatní a dřív než ostatní. Za příplatek.", "deal_en": "My pieces are stronger than anyone's, and sooner. At extra cost."},
	"innkeeper": {"cs": "Hostinská", "en": "Innkeeper", "sprite": "town_maid", "buys": [], "rate": 0.0,
		"hello_cs": "Postel, polévka a ticho. Tedy ticho až po desáté.", "hello_en": "A bed, soup and quiet. Well, quiet after ten.",
		"deal_cs": "Kdo se u nás vyspí, odchází úplně zdravý.", "deal_en": "Whoever sleeps here leaves in perfect health."},
	"pedlar": {"cs": "Potulný kupec", "en": "Travelling Pedlar", "sprite": "npc_merchant", "buys": STORY_STOCK, "rate": 0.35,
		"hello_cs": "Co unesu, to prodám. Ve městech mají větší výběr, ale to by se ti nechtělo šlapat.", "hello_en": "What I can carry, I can sell. The cities have more to choose from, but that's a long walk.",
		"deal_cs": "Jeden kus mám vždycky o pětinu levněji.", "deal_en": "One of my pieces is always a fifth cheaper."},
}
const GOODS := {
	"health": ["Lektvar zdraví", "Health potion", "Vypij ho klávesou [%s]. Vrátí 45 %% zdraví. Uneseš jich nejvýš pět.", "Drink it with [%s]. Restores 45%% of your health. You can carry five at most."],
	"mana": ["Lektvar many", "Mana potion", "Vypij ho klávesou [%s]. Vrátí 50 %% many. Uneseš jich nejvýš pět.", "Drink it with [%s]. Restores 50%% of your mana. You can carry five at most."],
	"rune": ["Runa nápovědy", "Hint rune", "Zaplatíš jí nápovědu u úkolu.", "Pays for a hint in an assignment."],
	"wisdom": ["Svitek vědění", "Scroll of wisdom", "Přidá jeden bod dovedností. V každém městě mají jen jeden.", "Adds one skill point. Each town has only one."],
	"ore": ["Ruda", "Ore", "Kovář z ní vylepšuje výstroj.", "The smith uses it to upgrade gear."],
	"rest": ["Nocleh s polévkou", "A bed and some soup", "Doplní všechno zdraví i manu.", "Restores all your health and mana."],
	"sack": ["Zajíc v pytli", "A pig in a poke", "Náhodný kus výstroje. Může v něm být lepší věc, než za kolik ho koupíš, ale spíš ne.", "A random piece of gear. It may be worth more than you pay, but probably not."],
}
const GOODS_ORDER := ["health", "mana", "rune", "wisdom", "ore", "rest", "sack", "coin"]
const SPECIAL := {4: ["wandmaker", "bookseller"], 7: ["armorer", "cobbler"], 11: ["jeweler", "smuggler"]}   ## čím je město známé


static func is_vendor(npc: String) -> bool:
	return npc in STORY_VENDORS or (npc.begins_with(PREFIX) and KINDS.has(npc.trim_prefix(PREFIX)))


static func kind_of(npc: String) -> Dictionary:
	return KINDS.get(npc.trim_prefix(PREFIX), {})


static func title(npc: String) -> String:
	return str(kind_of(npc).get(Loc.language, ""))


static func greeting(npc: String) -> Dictionary:
	var kind := kind_of(npc)
	if kind.is_empty():
		return {"cs": "Podívej se, jakou mám výstroj.", "en": "Have a look at my gear."}
	return {"cs": kind.hello_cs, "en": kind.hello_en}


static func deal(npc: String) -> String:
	return str(kind_of(npc).get("deal_" + Loc.language, ""))


## Kolikátou oblast má hráč hotovou (0 = ještě žádnou).
static func progress() -> int:
	var done := 0
	for region in range(1, 18):
		if Quests.state("r%d_main" % region) == "done":
			done = region
	return done


static func rotation() -> int:
	return int(GameState.play_time / ROTATION)


## Úrovně, které vede město v dané oblasti, od nejslabší.
static func stock(region: int) -> Array:
	if region == 4:
		return ["uncommon", "rare", "epic"]
	if region == 7:
		return ["rare", "epic", "legendary"]
	if region == 11:
		return ["epic", "legendary", "mythic"]
	return ["common", "uncommon"] if region <= 2 else ["uncommon", "rare"] if region <= 6 else ["rare", "epic"] if region <= 10 else ["epic", "legendary"]


static func value(slot: String, tier: String) -> float:
	return float(BASE[slot]) * float(WORTH[tier])


static func markup(region: int) -> float:
	return float(MARKUP.get(region, 1.0 + region * 0.02))


# ---------------------------------------------------------------- nabídka

## Nabídka obchodníka: [{type, slot, tier, style, price, was, need, key, limit, count}]. V jednu chvíli vždy stejná.
static func offers(npc: String, region: int) -> Array:
	if npc in STORY_VENDORS:
		var rare := npc == "trader"
		return STORY_STOCK.map(func(slot: String) -> Dictionary:
			return {"type": "gear", "slot": slot, "tier": "rare" if rare else "uncommon", "style": 0, "price": BASE[slot] * (3 if rare else 1)})
	var kind := npc.trim_prefix(PREFIX)
	var rnd := RandomNumberGenerator.new()
	rnd.seed = hash([kind, region, rotation()])
	var tiers := stock(region)
	var rate := markup(region) * (0.85 if kind in SPECIAL.get(region, []) else 1.0)
	var list: Array = []
	match kind:
		"armorer", "cobbler", "jeweler", "wandmaker":
			var slots: Array = KINDS[kind].buys
			if kind == "armorer" and bought("%s_%d" % [kind, region]) > 0:
				rate *= 0.75
			for tier: String in tiers:
				for slot: String in slots:
					list.append(_gear(slot, tier, rate, rnd))
			if kind == "wandmaker":
				var special := _gear("wand", tiers[1], rate * 0.8, rnd)
				special.style = rnd.randi_range(ItemData.WandStyle.CROWN, ItemData.WandStyle.EMBER)
				special.merge({"was": _price("wand", tiers[1], rate), "key": "daily_%d" % region, "limit": 1})
				list.push_front(special)
			elif kind == "cobbler":
				var pair := {"type": "pair", "slot": "boots", "tier": tiers[1], "style": 0, "need": NEEDS.get(tiers[1], 0)}
				pair.was = _price("boots", tiers[1], rate) + _price("gloves", tiers[1], rate)
				pair.price = roundi(pair.was * 0.7)
				list.push_front(pair)
		"smuggler":
			var order: Array = GameState.tiers.order
			var tier: String = order[mini(order.find(tiers.back()) + 1, order.size() - 1)]
			for slot in _pick(STORY_STOCK, 4, rnd):
				var piece := _gear(slot, tier, rate * 1.5, rnd)
				piece.need = maxi(0, int(piece.need) - 2)
				list.append(piece)
		"junk":
			for i in 3:
				list.append({"type": "sack", "price": sack_price(region), "key": "sack_%d_%d" % [region, i], "limit": 1})
		"alchemist":
			var each := {"health": _goods_price(12, region), "mana": _goods_price(10, region)}
			for what: String in each:
				list.append({"type": what, "count": 1, "price": each[what]})
			for what: String in each:
				list.append({"type": what, "count": 3, "price": each[what] * 2, "was": each[what] * 3})
		"bookseller":
			var rune := _goods_price(18, region)
			list.append({"type": "rune", "count": 1, "price": rune})
			list.append({"type": "rune", "count": 3, "price": roundi(rune * 3 * 0.75), "was": rune * 3})
			list.append({"type": "wisdom", "count": 1, "price": _goods_price(150, region), "key": "wisdom_%d" % region, "limit": 1, "forever": true})
		"miner":
			var ore := roundi(_goods_price(12, region) * rnd.randf_range(0.75, 1.35))
			list.append({"type": "ore", "count": 1, "price": ore})
			list.append({"type": "ore", "count": 5, "price": ore * 5})
			list.append({"type": "ore", "count": -1, "price": -ore_pays(ore)})
			list.append({"type": "ore", "count": -5, "price": -ore_pays(ore) * 5})
		"innkeeper":
			list.append({"type": "rest", "price": _goods_price(8, region)})
			list.append({"type": "health", "count": 1, "price": _goods_price(14, region)})
		"pedlar":
			for slot in _pick(STORY_STOCK, 4, rnd):
				list.append(_gear(slot, tiers[rnd.randi_range(0, 1)], rate, rnd))
			list[0].was = list[0].price
			list[0].price = roundi(list[0].price * 0.8)
			list.append({"type": "health", "count": 1, "price": _goods_price(14, region)})
			list.append({"type": "mana", "count": 1, "price": _goods_price(12, region)})
			list.append({"type": "rune", "count": 1, "price": _goods_price(20, region)})
	return list


static func _gear(slot: String, tier: String, rate: float, rnd: RandomNumberGenerator) -> Dictionary:
	var style := rnd.randi_range(0, ItemData.STYLE_COUNT - 1) if slot in ["armor", "wand"] else 0
	return {"type": "gear", "slot": slot, "tier": tier, "style": style, "price": _price(slot, tier, rate), "need": NEEDS.get(tier, 0)}


static func _price(slot: String, tier: String, rate: float) -> int:
	return maxi(1, roundi(value(slot, tier) * rate))


static func _goods_price(base: int, region: int) -> int:
	return roundi(base * (1.0 + region * 0.08))


static func ore_pays(price: int) -> int:
	return maxi(1, price * 2 / 5)


static func _pick(from: Array, count: int, rnd: RandomNumberGenerator) -> Array:
	var pool := from.duplicate()
	var picked: Array = []
	while picked.size() < count and not pool.is_empty():
		picked.append(pool.pop_at(rnd.randi_range(0, pool.size() - 1)))
	return picked


## Pytel vetešníka: šest z deseti kusů je nejslabší úrovně města, jeden z deseti nejsilnější (když už ji smí mít).
const SACK_ODDS := [0.6, 0.3, 0.1]

static func sack_tier(region: int, roll: float) -> String:
	var tiers := stock(region)
	var index := 0 if roll < SACK_ODDS[0] else 1 if roll < SACK_ODDS[0] + SACK_ODDS[1] else 2
	index = mini(index, tiers.size() - 1)
	while index > 0 and int(NEEDS.get(tiers[index], 0)) > progress():
		index -= 1
	return tiers[index]


static func sack_price(region: int) -> int:
	var average := 0.0
	for slot in STORY_STOCK:
		average += float(BASE[slot]) / STORY_STOCK.size()
	var expected := 0.0
	var at := 0.0
	for odds: float in SACK_ODDS:
		expected += odds * average * float(WORTH[sack_tier(region, at + odds * 0.5)])
		at += odds
	return roundi(expected * 0.75)


# ---------------------------------------------------------------- co už hráč koupil

## Kolikrát si hráč v téhle nabídce už něco vzal. Trvalé věci (Svitek vědění) mají vlastní paměť.
static func bought(key: String, forever := false) -> int:
	var book: Dictionary = GameState.market
	if not forever and int(book.get("rotation", -1)) != rotation():
		return 0
	return int(book.get("forever" if forever else "bought", {}).get(key, 0))


static func remember(key: String, forever := false) -> void:
	var book: Dictionary = GameState.market
	if int(book.get("rotation", -1)) != rotation():
		book.rotation = rotation()
		book.bought = {}
	var list: Dictionary = book.get_or_add("forever" if forever else "bought", {})
	list[key] = int(list.get(key, 0)) + 1


static func sold_out(offer: Dictionary) -> bool:
	return offer.has("limit") and bought(offer.key, offer.get("forever", false)) >= int(offer.limit)


## Proč nabídku teď nejde vzít; prázdný text = jde.
static func refusal(offer: Dictionary) -> String:
	var cs := Loc.language == "cs"
	if sold_out(offer):
		if offer.get("forever", false):
			return "Další tady už nemají." if cs else "They don't have another one here."
		return "Vyprodáno. Zkus to později." if cs else "Sold out. Try again later."
	if int(offer.get("need", 0)) > progress():
		var place := LearningProgress.region_name(int(offer.need))
		return ("Tohle ti prodám, až dokončíš oblast %s." if cs else "I'll sell you this once you've finished %s.") % place
	if offer.type in ["health", "mana"] and int(GameState.potions[offer.type]) + int(offer.count) > POTION_LIMIT:
		return ("Víc než %d jich neuneseš." if cs else "You can't carry more than %d.") % POTION_LIMIT
	if int(offer.get("count", 0)) < 0 and GameState.materials < -int(offer.count):
		return "Tolik rudy nemáš." if cs else "You don't have that much ore."
	if GameState.gold < int(offer.price):
		return ("Chybí ti %d zl. Zlato padá z nepřátel." if cs else "You are %d gold short. Enemies drop gold.") % (int(offer.price) - GameState.gold)
	return ""


# ---------------------------------------------------------------- výkup

## Kolik obchodník zaplatí za předmět; 0 = nevykupuje ho.
static func pays(npc: String, item: ItemData) -> int:
	var kind := kind_of(npc)
	if npc in STORY_VENDORS:
		kind = {"buys": STORY_STOCK, "rate": 0.35}
	if kind.is_empty() or item.relic != "" or not item.slot in kind.buys or not WORTH.has(item.tier):
		return 0
	return maxi(1, floori(value(item.slot, item.tier) * float(kind.rate)))


static func buys_gear(npc: String) -> bool:
	return npc in STORY_VENDORS or not kind_of(npc).get("buys", []).is_empty()


static func goods_name(type: String) -> String:
	return GOODS[type][0 if Loc.language == "cs" else 1]


static func goods_text(type: String) -> String:
	var text: String = GOODS[type][2 if Loc.language == "cs" else 3]
	return text % Controls.key_caption("potion_" + type) if text.contains("%s") else text.replace("%%", "%")


static func goods_icon(type: String) -> Texture2D:
	var texture := AtlasTexture.new()
	texture.atlas = load("res://assets/sprites/items/goods.png")
	texture.region = Rect2(GOODS_ORDER.find(type) * 48, 0, 48, 48)
	return texture
