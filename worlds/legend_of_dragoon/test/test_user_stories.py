from .bases import LegendOfDragoonTestBase


class TestMagicOilBlocks(LegendOfDragoonTestBase):
    options = {
        "lod_completion_condition": 2,
    }
    run_default_tests = False

    def test_magic_oil_needed_chapter_1(self) -> None:
        """Fueno shouldn't be accessed with out magic oil"""
        locations = ["Kongol 2", "Fueno Item Shop - Slot 1", "Dragoon Doel"]
        items = [["Magic Oil"]]

        self.assertAccessDependency(locations, items, only_check_listed=True)
