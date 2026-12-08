"""AltUI scripts: the format (assets/gen/script_format.py; internal design notes)."""
import os, sys, unittest
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "assets", "gen"))
import script_format as sf

SLOTS = ["Shirt", "Top", "Skirt", "Dress", "Neck", "Backpack", "Acc"]


def model(**kw):
    return sf.Model(pieces={"Skirt_A": "Acc", "Top_B": "Acc", "Bag_C": "Acc", "Neck_D": "Neck"}, slots=SLOTS, mods=["Pak_One"], **kw)


def states(sc): return [r.state for r in sc.rows]


class Header(unittest.TestCase):
    def test_kinds(self):
        self.assertEqual(sf.parse("altui script 1\n").kind, sf.KIND_OK)
        self.assertEqual(sf.parse("\n  # hello\n\tALTUI   Script 1  # v\nclothSlotReset X").kind, sf.KIND_OK)
        self.assertEqual(sf.parse("altui script 2\nclothSlotReset X").kind, sf.KIND_NEWER)
        self.assertEqual(sf.parse("altui script\n").kind, sf.KIND_BAD_HEADER)
        self.assertEqual(sf.parse("altui script one\n").kind, sf.KIND_BAD_HEADER)
        for text in ("", "clothSlotReset X\naltui script 1", '{"altui":"share","version":1}', "altui\nscript 1"):
            self.assertEqual(sf.parse(text).kind, sf.KIND_NONE, text)

    def test_a_newer_script_gives_no_rows(self):
        self.assertEqual(sf.parse("altui script 2\nclothSlotReset X").rows, [])


class Lines(unittest.TestCase):
    def test_words(self):
        for line, words in (("a  b\t c", ["a", "b", "c"]), ("a b # c d", ["a", "b"]), ('mod P "x # y"  # z', ["mod", "P", "x # y"]),
                            ('mod P "a \\"b\\" \\\\ c"', ["mod", "P", 'a "b" \\ c']), ('mod P ""', ["mod", "P", ""]), ("#x", []),
                            ('a "b c" d', ["a", "b c", "d"]), ("a\\\\b", ["a\\\\b"])):
            self.assertEqual(sf.split_line(line), words, line)

    def test_line_ends_and_numbers(self):
        sc = sf.parse("altui script 1\r\n\r\n# c\r\nclothSlotReset A\r\n\r\nclothSlotReset B\r\n")
        self.assertEqual([(r.ln, r.args) for r in sc.rows], [(4, ["A"]), (6, ["B"])])

    def test_case_does_not_matter(self):
        sc = sf.parse("altui script 1\nCLOTHSLOTMOVE skirt_a SKIRT WORN\nclothslotreset TOP_B")
        m = model(moved={"Top_B": "Top"}); rep = sf.check(sc, m)
        self.assertEqual((rep.move_n, rep.reset_n, rep.errors), (1, 1, [])); sf.run(sc, m)
        self.assertEqual(m.state(), ({"skirt_a": "Skirt"}, {"skirt_a"}))

    def test_mod_lines(self):
        sc = sf.parse('altui script 1\nclothSlotReset A\nmod Pak_Two "Second pack"\nclothSlotReset B\nmod -\nclothSlotReset C\nmod Pak_One\nclothSlotReset D')
        self.assertEqual([r.mod for r in sc.rows if r.cmd == sf.CMD_RESET], [None, "Pak_Two", None, "Pak_One"])
        self.assertEqual(sc.mod_names, {"pak_two": "Second pack"})


class Errors(unittest.TestCase):
    def test_every_kind_with_its_line(self):
        sc = sf.parse("altui script 1\nmove Skirt_A Skirt\nclothSlotMove Skirt_A\nclothSlotMove Skirt_A NoSlot\nclothSlotMove Skirt_A Skirt there\n"
                      "clothSlotMove Skirt_A Skirt worn more\nclothSlotReset\nclothSlotReset A B\nmod\nmod a b c\nclothSlotMove Top_B Top")
        rep = sf.check(sc, model())
        self.assertEqual(rep.errors, [(2, sf.ERR_COMMAND), (3, sf.ERR_ARGS), (4, sf.ERR_SLOT), (5, sf.ERR_ARGS), (6, sf.ERR_ARGS), (7, sf.ERR_ARGS),
                                      (8, sf.ERR_ARGS), (9, sf.ERR_ARGS), (10, sf.ERR_ARGS)])
        self.assertEqual(rep.move_n, 1)   # the rest of the script runs

    def test_a_bad_mod_line_changes_no_mod(self):
        sc = sf.parse("altui script 1\nmod Pak_Two\nmod a b c\nclothSlotReset X")
        self.assertEqual(sc.rows[-1].mod, "Pak_Two")

    def test_a_faulty_later_line_does_not_cancel_an_earlier_one(self):
        sc = sf.parse("altui script 1\nclothSlotMove Skirt_A Skirt\nclothSlotMove Skirt_A NoSlot")
        self.assertEqual(sf.check(sc, model()).move_n, 1); self.assertEqual(states(sc), [sf.ST_APPLY, sf.ST_ERROR])


class Check(unittest.TestCase):
    def test_the_last_line_of_a_piece_wins(self):
        sc = sf.parse("altui script 1\nclothSlotMove Skirt_A Top\nclothSlotReset Skirt_A\nclothSlotMove skirt_a Skirt worn")
        m = model(); rep = sf.check(sc, m)
        self.assertEqual(states(sc), [sf.ST_SUPERSEDED, sf.ST_SUPERSEDED, sf.ST_APPLY]); self.assertEqual((rep.move_n, rep.reset_n), (1, 0))

    def test_the_tables_own_slot_is_a_reset(self):
        sc = sf.parse("altui script 1\nclothSlotMove Neck_D Neck worn\nclothSlotMove Skirt_A Acc")
        m = model(moved={"Neck_D": "Dress"}, worn=["Neck_D"]); rep = sf.check(sc, m)
        self.assertEqual((rep.move_n, rep.reset_n, rep.same_n), (0, 1, 1)); sf.run(sc, m); self.assertEqual(m.state(), ({}, set()))

    def test_what_is_so_already_changes_nothing(self):
        sc = sf.parse("altui script 1\nclothSlotMove Skirt_A Skirt worn\nclothSlotMove Top_B Top\nclothSlotReset Bag_C\nclothSlotMove Neck_D Dress worn")
        m = model(moved={"Skirt_A": "Skirt", "Top_B": "Top", "Neck_D": "Dress"}, worn=["Skirt_A"]); rep = sf.check(sc, m)
        self.assertEqual((rep.same_n, rep.move_n, rep.reset_n), (3, 1, 0))   # Neck_D: the slot is right, "worn there" is not

    def test_missing_mods_and_unknown_pieces(self):
        sc = sf.parse('altui script 1\nmod Pak_Two "Second pack"\nclothSlotMove P1 Skirt\nclothSlotMove P2 Top worn\nmod Pak_One\nclothSlotMove Typo Skirt\n'
                      "mod -\nclothSlotMove Other Top\nclothSlotReset Gone\nclothSlotMove Skirt_A Skirt")
        m = model(); rep = sf.check(sc, m)
        self.assertEqual((rep.miss_mods, rep.unk_n, rep.unk_lines, rep.miss_n), ({"pak_two": 2}, 2, [6, 8], 4))
        self.assertEqual((rep.move_n, rep.same_n), (1, 1))   # a reset of a missing piece without an entry changes nothing

    def test_run_all_and_clean(self):
        text = "altui script 1\nmod Pak_Two\nclothSlotMove P1 Skirt worn\nmod -\nclothSlotMove Skirt_A Skirt"
        m = model(); sc = sf.parse(text); sf.check(sc, m); self.assertEqual(sf.run(sc, m, clean=True), (1, 0)); self.assertEqual(m.state(), ({"skirt_a": "Skirt"}, set()))
        m = model(); sc = sf.parse(text); sf.check(sc, m); self.assertEqual(sf.run(sc, m), (2, 0))
        self.assertEqual(m.state(), ({"skirt_a": "Skirt", "p1": "Skirt"}, {"p1"}))   # the entry waits for the mod
        sc = sf.parse("altui script 1\nclothSlotReset P1"); rep = sf.check(sc, m); self.assertEqual(rep.miss_n, 1); sf.run(sc, m)
        self.assertEqual(m.state(), ({"skirt_a": "Skirt"}, set()))

    def test_check_changes_nothing(self):
        m = model(); sc = sf.parse("altui script 1\nclothSlotMove Skirt_A Skirt worn"); sf.check(sc, m); self.assertEqual(m.state(), ({}, set()))


class Writer(unittest.TestCase):
    GROUPS = [("Pak_One", 'The "first" pack', [("Skirt_A", "Skirt", True, "Plaid skirt"), ("Top_B", "Top", False, "")]),
              (None, "", [("Neck_D", "Dress", True, "Choker # 2"), ("Odd name", "Acc", False, "odd")])]

    def test_text(self):
        self.assertEqual(sf.write(self.GROUPS), 'altui script 1\n\nmod Pak_One "The \\"first\\" pack"\nclothSlotMove Skirt_A Skirt worn   # Plaid skirt\n'
                         'clothSlotMove Top_B Top\n\nmod -\nclothSlotMove Neck_D Dress worn   # Choker # 2\nclothSlotMove "Odd name" Acc   # odd\n')

    def test_round_trip_and_undo(self):
        pieces = {"Skirt_A": "Acc", "Top_B": "Acc", "Neck_D": "Neck", "Odd name": "Neck"}
        m = sf.Model(pieces=pieces, slots=SLOTS, mods=["Pak_One"]); sc = sf.parse(sf.write(self.GROUPS)); rep = sf.check(sc, m)
        self.assertEqual((rep.errors, rep.move_n, sc.mod_names), ([], 4, {"pak_one": 'The "first" pack'})); sf.run(sc, m)
        self.assertEqual(m.state(), ({"skirt_a": "Skirt", "top_b": "Top", "neck_d": "Dress", "odd name": "Acc"}, {"skirt_a", "neck_d"}))
        sc = sf.parse(sf.write(self.GROUPS, undo=True)); rep = sf.check(sc, m); self.assertEqual((rep.errors, rep.reset_n), ([], 4)); sf.run(sc, m)
        self.assertEqual(m.state(), ({}, set()))


class Table(unittest.TestCase):
    def test_names_go_from_general_to_specific(self):
        for name, lo, hi in sf.COMMANDS:
            self.assertLessEqual(lo, hi)
            if name != "mod": self.assertRegex(name, r"^[a-z]+[A-Z][a-z]+[A-Z][a-z]+$")   # area, thing, action
        self.assertEqual([sf.command_number(n) for n in ("mod", "clothslotmove", "CLOTHSLOTRESET", "move", "reset")], [sf.CMD_MOD, sf.CMD_MOVE, sf.CMD_RESET, 0, 0])


if __name__ == "__main__": unittest.main()
