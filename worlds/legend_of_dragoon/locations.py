from __future__ import annotations

from typing import Dict, TYPE_CHECKING

from BaseClasses import LocationProgressType
from worlds.legend_of_dragoon.loc.additions import all_addition_locations_table, chapter_one_addition_unlock_table, \
    chapter_two_addition_unlock_table, chapter_three_addition_unlock_table, chapter_four_addition_unlock_table, \
    all_character_unlocks_table
from worlds.legend_of_dragoon.loc.chests import all_chests_table
from worlds.legend_of_dragoon.loc.enemies import enemy_table
from worlds.legend_of_dragoon.loc.events import events_table
from worlds.legend_of_dragoon.loc.location_data import LegendOfDragoonLocationData, LegendOfDragoonLocation
from worlds.legend_of_dragoon.loc.shops import all_shops_table, get_all_shops
from .item.item_data import LegendOfDragoonItem
from .loc.goods import goods_location_table
from .loc.magic import all_magic_locations_table, all_character_magic_unlocks_table
from .options import CompletionCondition

if TYPE_CHECKING:
    from .world import LegendOfDragoonWorld

all_location_table: Dict[str, LegendOfDragoonLocationData] = {
    **all_addition_locations_table,
    **all_chests_table,
    **events_table,
    **enemy_table,
    **goods_location_table,
    **all_shops_table,
    **all_magic_locations_table,
}

dynamic_location_table: Dict[str, LegendOfDragoonLocationData] = {}


def get_location_names_with_ids(location_names: list[str]) -> dict[str, int | None]:
    return {location_name: LOCATION_NAME_TO_ID[location_name] for location_name in location_names}


def get_locations_by_category(location_category: str) -> Dict[str, LegendOfDragoonLocationData]:
    return {name: data for name, data in dynamic_location_table.items() if data.category == location_category}


def get_locations_by_category_with_ids(location_category: str) -> Dict[str, int | None]:
    locs: Dict[str, LegendOfDragoonLocationData] = get_locations_by_category(location_category)
    return {location_name: locs[location_name].code for location_name in locs}


def get_locations_by_category_in_chapter(category, table):
    locs: Dict[str, LegendOfDragoonLocationData] = {name: data for name, data in table.items() if
                                                    data.category == category}
    return {location_name: locs[location_name].code for location_name in locs}


def setup_chapter_one(world):
    create_chapter_one_locations(world)
    setup_chapter_one_events(world)


def setup_chapter_two(world):
    if world.options.lod_completion_condition == CompletionCondition.option_chapter_1:
        return

    create_chapter_two_locations(world)
    setup_chapter_two_events(world)


def setup_chapter_three(world):
    goal = world.options.lod_completion_condition
    if goal == CompletionCondition.option_chapter_1 or goal == CompletionCondition.option_chapter_2:
        return

    create_chapter_three_locations(world)
    setup_chapter_three_events(world)


def setup_chapter_four(world):
    goal = world.options.lod_completion_condition
    if goal != CompletionCondition.option_chapter_4:
        return

    create_chapter_four_locations(world)
    setup_chapter_four_events(world)


def setup_addition_unlock_locations(world) -> None:
    # add guards
    chapter_tables = {
        1: chapter_one_addition_unlock_table,
        2: chapter_two_addition_unlock_table,
        3: chapter_three_addition_unlock_table,
        4: chapter_four_addition_unlock_table,
    }

    for chapter, table in chapter_tables.items():
        categories: Dict[str, str] = {}
        for data in table.values():
            categories[data.category] = ""

        for category in categories.keys():
            if chapter == 2 and world.options.lod_completion_condition == CompletionCondition.option_chapter_1:
                continue
            if chapter == 3 and world.options.lod_completion_condition in [CompletionCondition.option_chapter_1,
                                                                           CompletionCondition.option_chapter_2]:
                continue
            if chapter == 4 and world.options.lod_completion_condition != CompletionCondition.option_chapter_4:
                continue
            region = world.get_region(f"{category} Additions")
            locations = get_locations_by_category_in_chapter(category, table)

            region.add_locations(locations, LegendOfDragoonLocation)


def setup_addition_mastery_locations(world) -> None:
    for character, additions in all_character_unlocks_table.items():
        if character in ["Shana", "Miranda"]:
            continue
        region = world.get_region(f"{character} Additions")

        locations = {}
        for loc, data in all_addition_locations_table.items():
            if character not in loc or "Level" not in loc:
                continue

            goal = world.options.lod_completion_condition
            if "Level 4" in loc and goal < CompletionCondition.option_chapter_2:
                continue
            elif "Level 5" in loc and goal < CompletionCondition.option_chapter_3:
                continue

            locations.update({loc: data.code})
        region.add_locations(locations, LegendOfDragoonLocation)


def setup_addition_locations(world):
    setup_addition_unlock_locations(world)
    setup_addition_mastery_locations(world)


def create_all_locations(world: LegendOfDragoonWorld) -> None:
    dynamic_location_table.clear()
    dynamic_location_table.update(**enemy_table,
                                  **events_table,
                                  **all_chests_table,
                                  **goods_location_table
                                  )
    create_regular_locations(world)
    # create_events(world) - unused atm

    setup_chapter_one(world)
    setup_chapter_two(world)
    setup_chapter_three(world)
    setup_chapter_four(world)

    setup_addition_locations(world)


def create_regular_locations(world: LegendOfDragoonWorld) -> None:
    configure_shopsanity(world)
    configure_magicsanity(world)


def configure_magicsanity(world: LegendOfDragoonWorld) -> None:
    for character, locations in all_character_magic_unlocks_table.items():
        if character == "Lloyd" and not world.options.enable_lloyd:
            continue
        for number in range(world.options.magic_slots.value):
            location_key = f"{character} - Magic Level {number + 2} Unlock"
            location_data = locations.get(location_key)
            if location_data is None:
                continue
            dynamic_location_table[location_key] = location_data

    dart_spells = world.get_region("Dart Spells")
    lavitz_spells = world.get_region("Lavitz Spells")
    shana_spells = world.get_region("Shana Spells")
    rose_spells = world.get_region("Rose Spells")
    haschel_spells = world.get_region("Haschel Spells")
    albert_spells = world.get_region("Albert Spells")
    meru_spells = world.get_region("Meru Spells")
    kongol_spells = world.get_region("Kongol Spells")
    miranda_spells = world.get_region("Miranda Spells")

    dart_spells.add_locations(get_locations_by_category_with_ids("Dart"), LegendOfDragoonLocation)
    lavitz_spells.add_locations(get_locations_by_category_with_ids("Lavitz"), LegendOfDragoonLocation)
    shana_spells.add_locations(get_locations_by_category_with_ids("Shana"), LegendOfDragoonLocation)
    rose_spells.add_locations(get_locations_by_category_with_ids("Rose"), LegendOfDragoonLocation)
    haschel_spells.add_locations(get_locations_by_category_with_ids("Haschel"), LegendOfDragoonLocation)
    albert_spells.add_locations(get_locations_by_category_with_ids("Albert"), LegendOfDragoonLocation)
    meru_spells.add_locations(get_locations_by_category_with_ids("Meru"), LegendOfDragoonLocation)
    kongol_spells.add_locations(get_locations_by_category_with_ids("Kongol"), LegendOfDragoonLocation)
    miranda_spells.add_locations(get_locations_by_category_with_ids("Miranda"), LegendOfDragoonLocation)

    if world.options.enable_lloyd:
        lloyd_spells = world.get_region("Lloyd Spells")
        lloyd_spells.add_locations(get_locations_by_category_with_ids("Lloyd"))


def configure_shopsanity(world: LegendOfDragoonWorld) -> None:
    if not world.options.enable_shopsanity.value:
        return
    default_slots = world.options.default_shop_slots.value
    missable_slots = world.options.missable_shop_slots.value
    shops = get_all_shops(default_slots, missable_slots)
    dynamic_location_table.update(shops)


def create_chapter_one_locations(world):
    seles = world.get_region("Seles")
    forest = world.get_region("Forest")
    hellena_prison_01 = world.get_region("Hellena Prison 01")
    hellena_prison_02 = world.get_region("Hellena Prison 02")
    prairie = world.get_region("Prairie")
    limestone_cave = world.get_region("Limestone Cave")
    bale = world.get_region("Bale")
    hoax = world.get_region("Hoax")
    marshland = world.get_region("Marshland")
    volcano_villude = world.get_region("Volcano Villude")
    dragons_nest = world.get_region("Dragon's Nest")
    lohan = world.get_region("Lohan")
    shrine_of_shirley = world.get_region("Shrine of Shirley")
    kazas = world.get_region("Kazas")
    black_castle = world.get_region("Black Castle")
    black_castle_throne_room = world.get_region("Black Castle Throne Room")

    seles.add_locations(get_locations_by_category_with_ids("Seles"), LegendOfDragoonLocation)
    forest.add_locations(get_locations_by_category_with_ids("Forest"), LegendOfDragoonLocation)
    prairie.add_locations(get_locations_by_category_with_ids("Prairie"), LegendOfDragoonLocation)
    limestone_cave.add_locations(get_locations_by_category_with_ids("Limestone Cave"), LegendOfDragoonLocation)
    bale.add_locations(get_locations_by_category_with_ids("Bale"), LegendOfDragoonLocation)
    hoax.add_locations(get_locations_by_category_with_ids("Hoax"), LegendOfDragoonLocation)
    marshland.add_locations(get_locations_by_category_with_ids("Marshland"), LegendOfDragoonLocation)

    shrine_of_shirley.add_locations(get_locations_by_category_with_ids("Shrine of Shirley"), LegendOfDragoonLocation)
    dragons_nest.add_locations(get_locations_by_category_with_ids("Dragon's Nest"), LegendOfDragoonLocation)
    kazas.add_locations(get_locations_by_category_with_ids("Kazas"), LegendOfDragoonLocation)
    black_castle.add_locations(get_locations_by_category_with_ids("Black Castle"), LegendOfDragoonLocation)
    black_castle_throne_room.add_locations(get_locations_by_category_with_ids("Black Castle Throne Room"),
                                           LegendOfDragoonLocation)

    hellena_prison_01.add_locations(get_locations_by_category_with_ids("Hellena Prison 01"), LegendOfDragoonLocation)
    hellena_prison_02.add_locations(get_locations_by_category_with_ids("Hellena Prison 02"), LegendOfDragoonLocation)
    volcano_villude.add_locations(get_locations_by_category_with_ids("Volcano Villude"), LegendOfDragoonLocation)

    lohan_locations = {}

    for name, id in get_locations_by_category_with_ids("Lohan").items():
        if name == "Gold Dragoon Spirit" and world.options.lod_completion_condition.value == CompletionCondition.option_chapter_1:
            continue
        lohan_locations.update({name: id})
    lohan.add_locations(lohan_locations, LegendOfDragoonLocation)


def create_chapter_two_locations(world):
    fletz = world.get_region("Fletz")
    barrens = world.get_region("Barrens")
    donau = world.get_region("Donau")
    fletz_castle = world.get_region("Fletz Castle")
    valley_of_corrupted_gravity = world.get_region("Valley of Corrupted Gravity")
    home_of_giganto = world.get_region("Home of Giganto")
    queen_fury = world.get_region("Queen Fury")
    phantom_ship = world.get_region("Phantom Ship")
    lidiera = world.get_region("Lidiera")
    underwater_cavern = world.get_region("Underwater Cavern")
    fueno = world.get_region("Fueno")
    fletz.add_locations(get_locations_by_category_with_ids("Fletz"), LegendOfDragoonLocation)
    fletz_castle.add_locations(get_locations_by_category_with_ids("Fletz Castle"), LegendOfDragoonLocation)
    barrens.add_locations(get_locations_by_category_with_ids("Barrens"), LegendOfDragoonLocation)
    donau.add_locations(get_locations_by_category_with_ids("Donau"), LegendOfDragoonLocation)
    valley_of_corrupted_gravity.add_locations(get_locations_by_category_with_ids("Valley of Corrupted Gravity"),
                                              LegendOfDragoonLocation)
    home_of_giganto.add_locations(get_locations_by_category_with_ids("Home of Giganto"), LegendOfDragoonLocation)
    queen_fury.add_locations(get_locations_by_category_with_ids("Queen Fury"), LegendOfDragoonLocation)
    lidiera.add_locations(get_locations_by_category_with_ids("Lidiera"), LegendOfDragoonLocation)
    underwater_cavern.add_locations(get_locations_by_category_with_ids("Underwater Cavern"), LegendOfDragoonLocation)
    fueno.add_locations(get_locations_by_category_with_ids("Fueno"), LegendOfDragoonLocation)

    phantom_ship_locations = {}
    for name, id in get_locations_by_category_with_ids("Phantom Ship").items():
        loc = LegendOfDragoonLocation(world.player, name, LOCATION_NAME_TO_ID[name], phantom_ship)
        if "Phantom Ship - Chest Puzzle Level 1" not in name:
            phantom_ship.locations.append(loc)
            continue

        if world.options.include_ship_puzzle_chest:
            phantom_ship_locations.update({name: id})
        else:
            loc.progress_type = LocationProgressType.EXCLUDED
            phantom_ship.locations.append(loc)

    phantom_ship.add_locations(phantom_ship_locations, LegendOfDragoonLocation)


def create_chapter_three_locations(world):
    furni = world.get_region("Furni")
    evergreen_forest = world.get_region("Evergreen Forest")
    deningrad = world.get_region("Deningrad")
    neet = world.get_region("Neet")
    wingly_forest = world.get_region("Wingly Forest")
    forbidden_land = world.get_region("Forbidden Land")
    mortal_dragon_mountain = world.get_region("Mortal Dragon Mountain")
    kashua_glacier = world.get_region("Kashua Glacier")
    tower_of_flanvel = world.get_region("Tower of Flanvel")
    snowfield = world.get_region("Snowfield")
    fort_magrad = world.get_region("Fort Magrad")
    vellweb = world.get_region("Vellweb")

    furni.add_locations(get_locations_by_category_with_ids("Furni"), LegendOfDragoonLocation)
    evergreen_forest.add_locations(get_locations_by_category_with_ids("Evergreen Forest"), LegendOfDragoonLocation)
    deningrad.add_locations(get_locations_by_category_with_ids("Deningrad"), LegendOfDragoonLocation)
    neet.add_locations(get_locations_by_category_with_ids("Neet"), LegendOfDragoonLocation)
    wingly_forest.add_locations(get_locations_by_category_with_ids("Wingly Forest"), LegendOfDragoonLocation)
    forbidden_land.add_locations(get_locations_by_category_with_ids("Forbidden Land"), LegendOfDragoonLocation)
    vellweb.add_locations(get_locations_by_category_with_ids("Vellweb"), LegendOfDragoonLocation)
    mortal_dragon_mountain.add_locations(get_locations_by_category_with_ids("Mortal Dragon Mountain"),
                                         LegendOfDragoonLocation)
    kashua_glacier.add_locations(get_locations_by_category_with_ids("Kashua Glacier"), LegendOfDragoonLocation)

    tower_of_flanvel_locations = {}
    for name, id in get_locations_by_category_with_ids("Tower of Flanvel").items():
        loc = LegendOfDragoonLocation(world.player, name, LOCATION_NAME_TO_ID[name], tower_of_flanvel)
        if "Faust Battle" not in name:
            tower_of_flanvel.locations.append(loc)
            continue

        if world.options.include_faust and world.options.lod_completion_condition.value == CompletionCondition.option_chapter_4:
            tower_of_flanvel_locations.update({name: id})
        else:
            loc.progress_type = LocationProgressType.EXCLUDED
            tower_of_flanvel.locations.append(loc)

    tower_of_flanvel.add_locations(tower_of_flanvel_locations, LegendOfDragoonLocation)

    snowfield.add_locations(get_locations_by_category_with_ids("Snowfield"), LegendOfDragoonLocation)
    fort_magrad.add_locations(get_locations_by_category_with_ids("Fort Magrad"), LegendOfDragoonLocation)


def create_chapter_four_locations(world):
    death_frontier = world.get_region("Death Frontier")
    ulara = world.get_region("Ulara")
    rouge = world.get_region("Rouge")
    aglis = world.get_region("Aglis")
    zenebatos = world.get_region("Zenebatos")
    mayfil = world.get_region("Mayfil")
    divine_tree = world.get_region("Divine Tree")
    moon_that_never_sets = world.get_region("Moon That Never Sets")

    death_frontier.add_locations(get_locations_by_category_with_ids("Death Frontier"), LegendOfDragoonLocation)
    ulara.add_locations(get_locations_by_category_with_ids("Ulara"), LegendOfDragoonLocation)
    rouge.add_locations(get_locations_by_category_with_ids("Rouge"), LegendOfDragoonLocation)
    aglis.add_locations(get_locations_by_category_with_ids("Aglis"), LegendOfDragoonLocation)
    zenebatos.add_locations(get_locations_by_category_with_ids("Zenebatos"), LegendOfDragoonLocation)
    mayfil.add_locations(get_locations_by_category_with_ids("Mayfil"), LegendOfDragoonLocation)
    divine_tree.add_locations(get_locations_by_category_with_ids("Divine Tree"), LegendOfDragoonLocation)
    moon_that_never_sets.add_locations(get_locations_by_category_with_ids("Moon That Never Sets"),
                                       LegendOfDragoonLocation)


def setup_chapter_one_events(world):
    seles = world.get_region("Seles")
    hellena_prison_01 = world.get_region("Hellena Prison 01")
    hellena_prison_02 = world.get_region("Hellena Prison 02")
    limestone_cave = world.get_region("Limestone Cave")
    hoax = world.get_region("Hoax")
    volcano_villude = world.get_region("Volcano Villude")
    dragons_nest = world.get_region("Dragon's Nest")
    lohan = world.get_region("Lohan")
    shrine_of_shirley = world.get_region("Shrine of Shirley")
    black_castle = world.get_region("Black Castle")
    black_castle_throne_room = world.get_region("Black Castle Throne Room")

    seles.add_event("Defeat Commander", "Commander", location_type=LegendOfDragoonLocation,
                    item_type=LegendOfDragoonItem)
    hellena_prison_01.add_event("Defeat Fruegel 1", "Fruegel 1",
                                location_type=LegendOfDragoonLocation,
                                item_type=LegendOfDragoonItem)
    limestone_cave.add_event("Defeat Urobolus", "Urobolus", location_type=LegendOfDragoonLocation,
                             item_type=LegendOfDragoonItem)
    hoax.add_event("Defeat Kongol 1", "Kongol 1", location_type=LegendOfDragoonLocation, item_type=LegendOfDragoonItem)
    volcano_villude.add_event("Defeat Volcano Virage", "Volcano Virage", location_type=LegendOfDragoonLocation,
                              item_type=LegendOfDragoonItem)
    volcano_villude.add_event("Defeat Firebird", "Firebird", location_type=LegendOfDragoonLocation,
                              item_type=LegendOfDragoonItem)
    dragons_nest.add_event("Defeat Greham", "Greham", location_type=LegendOfDragoonLocation,
                           item_type=LegendOfDragoonItem)
    shrine_of_shirley.add_event("Defeat Shirley", "Shirley", location_type=LegendOfDragoonLocation,
                                item_type=LegendOfDragoonItem)
    lohan.add_event("Lose to Lloyd", "Lloyd 1", location_type=LegendOfDragoonLocation, item_type=LegendOfDragoonItem)
    hellena_prison_02.add_event("Defeat Fruegel 2", "Fruegel 2", location_type=LegendOfDragoonLocation,
                                item_type=LegendOfDragoonItem)
    black_castle.add_event("Defeat Kongol 2", "Kongol 2", location_type=LegendOfDragoonLocation,
                           item_type=LegendOfDragoonItem)
    black_castle_throne_room.add_event("Defeat Dragoon Doel", "Dragoon Doel", location_type=LegendOfDragoonLocation,
                                       item_type=LegendOfDragoonItem)


def setup_chapter_two_events(world):
    fletz = world.get_region("Fletz")
    barrens = world.get_region("Barrens")
    donau = world.get_region("Donau")
    fletz_castle = world.get_region("Fletz Castle")
    valley_of_corrupted_gravity = world.get_region("Valley of Corrupted Gravity")
    home_of_giganto = world.get_region("Home of Giganto")
    queen_fury = world.get_region("Queen Fury")
    phantom_ship = world.get_region("Phantom Ship")
    lidiera = world.get_region("Lidiera")
    underwater_cavern = world.get_region("Underwater Cavern")
    fueno = world.get_region("Fueno")

    barrens.add_event("Mappi Steals Orb", "Mappi Steals Orb", location_type=LegendOfDragoonLocation,
                      item_type=LegendOfDragoonItem)
    valley_of_corrupted_gravity.add_event("Defeat Valley Virage", "Valley Virage",
                                          location_type=LegendOfDragoonLocation, item_type=LegendOfDragoonItem)
    home_of_giganto.add_event("Defeat Gehrich", "Gehrich", location_type=LegendOfDragoonLocation,
                              item_type=LegendOfDragoonItem)
    fletz_castle.add_event("Defeat Lenus 1", "Lenus 1", location_type=LegendOfDragoonLocation,
                           item_type=LegendOfDragoonItem)
    phantom_ship.add_event("Defeat Ghost Commander", "Ghost Commander", location_type=LegendOfDragoonLocation,
                           item_type=LegendOfDragoonItem)
    underwater_cavern.add_event("Defeat Lenus & Regole", "Lenus 2", location_type=LegendOfDragoonLocation,
                                item_type=LegendOfDragoonItem)


def setup_chapter_three_events(world):
    furni = world.get_region("Furni")
    evergreen_forest = world.get_region("Evergreen Forest")
    deningrad = world.get_region("Deningrad")
    neet = world.get_region("Neet")
    wingly_forest = world.get_region("Wingly Forest")
    forbidden_land = world.get_region("Forbidden Land")
    mortal_dragon_mountain = world.get_region("Mortal Dragon Mountain")
    kashua_glacier = world.get_region("Kashua Glacier")
    tower_of_flanvel = world.get_region("Tower of Flanvel")
    snowfield = world.get_region("Snowfield")
    fort_magrad = world.get_region("Fort Magrad")
    vellweb = world.get_region("Vellweb")

    evergreen_forest.add_event("Defeat Kamuy", "Kamuy", location_type=LegendOfDragoonLocation,
                               item_type=LegendOfDragoonItem)
    deningrad.add_event("Talk to Ute", "Talk to Ute", location_type=LegendOfDragoonLocation,
                        item_type=LegendOfDragoonItem)
    forbidden_land.add_event("Defeat Kadessa Virage", "Kadessa Virage", location_type=LegendOfDragoonLocation,
                             item_type=LegendOfDragoonItem)
    forbidden_land.add_event("Defeat Grand Jewel", "Grand Jewel", location_type=LegendOfDragoonLocation,
                             item_type=LegendOfDragoonItem)
    mortal_dragon_mountain.add_event("Defeat Divine Dragon", "Divine Dragon", location_type=LegendOfDragoonLocation,
                                     item_type=LegendOfDragoonItem)
    kashua_glacier.add_event("Defeat Windigo", "Windigo", location_type=LegendOfDragoonLocation,
                             item_type=LegendOfDragoonItem)
    tower_of_flanvel.add_event("Defeat Lloyd", "Lloyd 2", location_type=LegendOfDragoonLocation,
                               item_type=LegendOfDragoonItem)
    tower_of_flanvel.add_event("Defeat Magician Faust", "Faust", location_type=LegendOfDragoonLocation,
                               item_type=LegendOfDragoonItem)
    snowfield.add_event("Defeat Polter", "Polter", location_type=LegendOfDragoonLocation, item_type=LegendOfDragoonItem)


def setup_chapter_four_events(world):
    death_frontier = world.get_region("Death Frontier")
    ulara = world.get_region("Ulara")
    rouge = world.get_region("Rouge")
    aglis = world.get_region("Aglis")
    zenebatos = world.get_region("Zenebatos")
    mayfil = world.get_region("Mayfil")
    divine_tree = world.get_region("Divine Tree")
    moon_that_never_sets = world.get_region("Moon That Never Sets")

    ulara.add_event("Unlock Ulara Teleporter", "Ulara Teleporter", location_type=LegendOfDragoonLocation,
                    item_type=LegendOfDragoonItem)
    aglis.add_event("Defeat Kraken", "Kraken", location_type=LegendOfDragoonLocation, item_type=LegendOfDragoonItem)

    mayfil.add_event("Defeat Feyrbrand", "Feyrbrand", location_type=LegendOfDragoonLocation,
                     item_type=LegendOfDragoonItem)
    mayfil.add_event("Defeat Regole", "Regole", location_type=LegendOfDragoonLocation, item_type=LegendOfDragoonItem)
    mayfil.add_event("Defeat Divine Dragon Ghost", "Divine Dragon Ghost", location_type=LegendOfDragoonLocation,
                     item_type=LegendOfDragoonItem)
    mayfil.add_event("Defeat Zackwell", "Zackwell", location_type=LegendOfDragoonLocation,
                     item_type=LegendOfDragoonItem)
    divine_tree.add_event("Defeat Imago", "Imago", location_type=LegendOfDragoonLocation, item_type=LegendOfDragoonItem)
    moon_that_never_sets.add_event("Defeat Moon Virage", "Moon Virage", location_type=LegendOfDragoonLocation,
                                   item_type=LegendOfDragoonItem)
    moon_that_never_sets.add_event("Defeat Zieg", "Zieg", location_type=LegendOfDragoonLocation,
                                   item_type=LegendOfDragoonItem)
    moon_that_never_sets.add_event("Defeat Melbu Frahma", "Melbu Frahma", location_type=LegendOfDragoonLocation,
                                   item_type=LegendOfDragoonItem)


def create_events(world: LegendOfDragoonWorld) -> None:
    pass


LOCATION_NAME_TO_ID = {name: data.code for name, data in all_location_table.items()}
