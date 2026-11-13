import json
from pathlib import Path
import tempfile
import unittest

import harness_stats


def assistant(model, *tool_uses, sidechain=False, context=0):
    return {
        "type": "assistant",
        "isSidechain": sidechain,
        "message": {
            "model": model,
            "usage": {"input_tokens": context},
            "content": [{"type": "tool_use", "name": name, "input": arguments} for name, arguments in tool_uses],
        },
    }


class HarnessStatsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.projects = Path(self.temp.name)

    def write(self, project, name, entries, raw_lines=()):
        folder = self.projects / project
        folder.mkdir(parents=True, exist_ok=True)
        lines = [json.dumps(entry, ensure_ascii=False) for entry in entries] + list(raw_lines)
        (folder / name).write_text("\n".join(lines) + "\n", encoding="utf-8")

    def test_counts_main_conversation_behaviour(self):
        self.write("-p", "a.jsonl", [
            assistant("claude-sonnet-5-5",
                      ("Bash", {"command": "cd /repo && grep -rn foo src"}),
                      ("Bash", {"command": "npm run test"}),
                      ("Read", {"file_path": "/tmp/shot.PNG"}),
                      ("Read", {"file_path": "/home/u/.ai-global/governance/20-judgment.md"}),
                      context=1200),
            assistant("claude-sonnet-5-5",
                      ("Agent", {"subagent_type": "Explore", "model": "opus", "prompt": "找出設定檔"}),
                      ("Agent", {"subagent_type": "general-purpose", "prompt": "驗收條件：測試全過"}),
                      ("Agent", {"subagent_type": "coder", "model": "opus", "prompt": "acceptance: exit 0"})),
            {"type": "system", "subtype": "compact_boundary"},
        ])
        totals = harness_stats.collect(self.projects)
        self.assertEqual(totals["sessions"], 1)
        self.assertEqual(totals["tool_calls"]["sonnet-5-5"], 7)
        self.assertEqual(totals["agent_calls"]["sonnet-5-5"], 3)
        self.assertEqual(totals["bash_read_like"], 1)
        self.assertEqual(totals["bash_test_like"], 1)
        self.assertEqual(totals["image_reads"], 1)
        self.assertEqual(totals["dispatches"], 3)
        self.assertEqual(totals["dispatches_with_acceptance"], 2)
        self.assertEqual(totals["builtin_opus"], 1)
        self.assertEqual(totals["builtin_without_model"], 1)
        self.assertEqual(totals["sessions_reading_governance"], 1)
        self.assertEqual(totals["governance_sessions"]["20-judgment.md"], 1)
        self.assertEqual(totals["compactions"], 1)
        self.assertEqual(totals["max_context"], 1200)

    def test_skips_sidechains_broken_lines_and_idle_sessions(self):
        self.write("-p", "side.jsonl", [
            assistant("claude-opus-5-5", ("Bash", {"command": "cat secret.txt"}), sidechain=True),
        ], raw_lines=["{not json", "[1, 2]"])
        self.write("-p", "empty.jsonl", [{"type": "user", "message": {"content": "hi"}}])
        totals = harness_stats.collect(self.projects)
        self.assertEqual(totals["sessions"], 0)
        self.assertEqual(totals["bash_read_like"], 0)

    def test_days_filter_excludes_old_transcripts(self):
        self.write("-p", "old.jsonl", [assistant("claude-opus-5-5", ("Bash", {"command": "ls"}))])
        path = self.projects / "-p" / "old.jsonl"
        future = path.stat().st_mtime + 10 * 86400
        self.assertEqual(harness_stats.collect(self.projects, days=3, now=future)["sessions"], 0)
        self.assertEqual(harness_stats.collect(self.projects, days=30, now=future)["sessions"], 1)

    def test_render_never_prints_prompt_or_command_text(self):
        self.write("-p", "a.jsonl", [
            assistant("claude-opus-5-5",
                      ("Bash", {"command": "grep TOPSECRETMARK file"}),
                      ("Agent", {"subagent_type": "Explore", "prompt": "TOPSECRETMARK 驗收"})),
        ])
        output = harness_stats.render(harness_stats.collect(self.projects))
        self.assertNotIn("TOPSECRETMARK", output)
        self.assertIn("1/1 = 100.0%", output)

    def test_missing_projects_dir_is_an_error(self):
        self.assertEqual(harness_stats.main(["--projects-dir", str(self.projects / "nope")]), 1)


if __name__ == "__main__":
    unittest.main()
