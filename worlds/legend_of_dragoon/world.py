from typing import Mapping, Any, Dict

from BaseClasses import MultiWorld
from Options import OptionError
from rule_builder.cached_world import CachedRuleBuilderWorld
from . import items, locations, regions, rules, web_world, options as lod_options
from .game_id import lod_name
from .item.item_data import LegendOfDragoonItem
from .loc.location_data import LegendOfDragoonLocationData


class LegendOfDragoonWorld(CachedRuleBuilderWorld):
    """
    The Legend of Dragoon is a role-playing game developed and published by Sony Computer Entertainment for the video game console PlayStation.
    It was first released in Japan on December 2, 1999, in North America on June 11, 2000, and on January 19, 2001 in Europe.
    It was re-released in PlayStation Network December 22, 2010 in Japan and May 1, 2012 in North America.
    The game follows a young man, Dart Feld, on his journey through a world of magic, where ancient dragon warriors
    called Dragoons exist, to fight against evil forces who are threatening to destroy the world.
    """

    game = lod_name
    web = web_world.LegendOfDragoonWebWorld()

    # Options
    options_dataclass = lod_options.LegendOfDragoonOptions
    options: lod_options.LegendOfDragoonOptions

    location_name_to_id = locations.LOCATION_NAME_TO_ID
    item_name_to_id = items.ITEM_NAME_TO_ID

    def __init__(self, multiworld: MultiWorld, player: int):
        super().__init__(multiworld, player)
        self.dynamic_location_table: Dict[str, LegendOfDragoonLocationData] = {}

    origin_region_name = "Menu"

    def create_regions(self):
        regions.create_and_connect_regions(self)
        locations.create_all_locations(self)

    def set_rules(self):
        rules.set_all_rules(self)

    def create_item(self, name: str) -> LegendOfDragoonItem:
        return items.create_item(self, name)

    def create_items(self):
        items.create_all_items(self)

    def get_filler_item_name(self) -> str:
        return items.get_random_filler_item_name(self)

    def fill_slot_data(self) -> Mapping[str, Any]:
        # If you need access to the player's chosen options on the client side, there is a helper for that.
        return {
            "addition_randomizer": self.options.addition_randomizer.value,
            "magic_randomizer": self.options.magic_randomizer.value,
            "lod_completion_condition": self.options.lod_completion_condition.value,
            "enable_shop_sanity": self.options.enable_shopsanity.value,
            "world_version": self.world_version,
            "maximum_shop_price": self.options.maximum_shop_price.value,
            "minimum_shop_price": self.options.minimum_shop_price.value,
            "allow_repeat_consumables": self.options.allow_repeat_consumables.value,
            "death_link": self.options.death_link.value,
            "default_shop_slots": self.options.default_shop_slots.value,
            "missable_shop_slots": self.options.missable_shop_slots.value,
        }

    def get_locations_by_category(self, location_category: str) -> Dict[str, LegendOfDragoonLocationData]:
        return {name: data for name, data in self.dynamic_location_table.items() if data.category == location_category}

    def get_locations_by_category_with_ids(self, location_category: str) -> Dict[str, int | None]:
        locs: Dict[str, LegendOfDragoonLocationData] = self.get_locations_by_category(location_category)
        return {location_name: locs[location_name].code for location_name in locs}

    def generate_early(self) -> None:
        if self.options.enable_lloyd:
            return

        if self.options.starting_character == lod_options.StartingCharacter.option_lloyd:
            self.options.starting_character.value = lod_options.StartingCharacter.default
            # uncomment when we can detect rando option value
            # raise OptionError(f"{self.player_name}: Cannot pick Lloyd as starting character if not enabled")
