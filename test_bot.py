import unittest
from unittest.mock import patch, mock_open
import bot


class Tests(unittest.TestCase):
    rows = bot.load(bot.DEMO)

    def ask(self, query):
        return bot.reply(query, self.rows)

    def test_sort(self):
        result = bot.reply("Demo City 2017 2.0", self.rows[::-1])
        self.assertLess(result.index("6500"), result.index("7200"))

    def test_normalization(self):
        self.assertEqual(self.ask(" DEMO   City 2017 2,0"), self.ask("demo city 2017 2.0"))

    def test_boundaries(self):
        for year in (2015, 2019):
            self.assertIn("SAMPLE-60", self.ask(f"Demo City {year} 2.0"))
        self.assertNotIn("SAMPLE-60", self.ask("Demo City 2020 2.0"))

    def test_engine(self):
        self.assertNotIn("SAMPLE-55", self.ask("Demo City 2017 2.0"))

    def test_unknown(self):
        self.assertIn("нет точного", self.ask("киа оптима 2017 2,0"))

    def test_invalid(self):
        for q in ["", "/start", "Demo City xxxx 2.0", "Demo City ²²²² 2.0"]:
            self.assertIn(bot.HELP, self.ask(q))

    def test_bad_range(self):
        csv = bot.DEMO.read_text().replace("2015", "2021")
        with patch("builtins.open", mock_open(read_data=csv)):
            self.assertRaises(ValueError, bot.load, "bad.csv")

    def test_private_chat(self):
        messages = [{"update_id": i, "message": {"chat": {"type": kind, "id": i},
                     "text": "Demo City 2017 2.0"}} for i, kind in enumerate(["group", "private"])]
        with patch.dict(bot.os.environ, BOT_TOKEN="dummy"), patch("bot.urlopen") as http:
            http.return_value.__enter__.return_value.read.side_effect = [
                bot.json.dumps(dict(ok=True, result=messages)), '{"ok":true,"result":{}}', KeyboardInterrupt]
            self.assertRaises(KeyboardInterrupt, bot.serve, self.rows, True)
            sent = bot.json.loads(http.call_args_list[1].args[0].data)
            self.assertEqual(sent["chat_id"], 1)
            self.assertIn("ДЕМО", sent["text"])
