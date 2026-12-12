"""Offline tests using disposable Git repositories; no hardware needed."""
import pathlib
import subprocess
import tempfile
import unittest

from audit import audit, changed_paths, gitlinks


class TestAudit(unittest.TestCase):
  def setUp(self):
    self.tmp = tempfile.TemporaryDirectory()
    self.addCleanup(self.tmp.cleanup)
    self.root = pathlib.Path(self.tmp.name) / "parent"
    self.sub = pathlib.Path(self.tmp.name) / "dependency"
    for repo in (self.root, self.sub):
      repo.mkdir()
      self.run_git(repo, "init", "-q")
      self.run_git(repo, "config", "user.email", "test@example.invalid")
      self.run_git(repo, "config", "user.name", "Audit test")
      (repo / "initial.txt").write_text("baseline\n")
      self.run_git(repo, "add", ".")
      self.run_git(repo, "commit", "-qm", "initial")
    self.pin = self.run_git(self.sub, "rev-parse", "HEAD")
    self.run_git(self.root, "-c", "protocol.file.allow=always", "submodule", "add", "-q", str(self.sub), "opendbc_repo")
    self.baseline = self.commit("baseline")

  def run_git(self, repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args], stderr=subprocess.PIPE, text=True).strip()

  def commit(self, message):
    self.run_git(self.root, "add", ".")
    self.run_git(self.root, "commit", "-qm", message)
    return self.run_git(self.root, "rev-parse", "HEAD")

  def check(self):
    return audit(self.root, self.baseline, self.pin)

  def test_clean_baseline(self):
    result = self.check()
    self.assertTrue(result["audit_passed"], result)
    self.assertFalse(result["road_use_approved"])
    self.assertEqual(gitlinks(self.root, "HEAD"), {"opendbc_repo": self.pin})

  def test_allowed_offline_file(self):
    path = self.root / "tools/elantra_port/README.md"
    path.parent.mkdir(parents=True)
    path.write_text("offline documentation\n")
    head = self.commit("docs")
    self.assertEqual(changed_paths(self.root, self.baseline, head), {"tools/elantra_port/README.md"})
    self.assertTrue(self.check()["audit_passed"])

  def test_unreviewed_change(self):
    (self.root / "initial.txt").write_text("changed\n")
    self.commit("unreviewed change")
    result = self.check()
    self.assertFalse(result["audit_passed"])
    self.assertEqual(result["unexpected_paths"], ["initial.txt"])

  def test_dirty_tree(self):
    (self.root / "untracked.txt").write_text("untracked")
    self.assertFalse(self.check()["audit_passed"])

  def test_dirty_submodule(self):
    (self.root / "opendbc_repo" / "initial.txt").write_text("dirty")
    result = self.check()
    self.assertFalse(result["audit_passed"])
    self.assertFalse(result["submodules"]["opendbc_repo"]["clean"])

  def test_missing_submodule(self):
    self.run_git(self.root, "submodule", "deinit", "-f", "opendbc_repo")
    result = self.check()
    self.assertFalse(result["audit_passed"])
    self.assertIsNone(result["submodules"]["opendbc_repo"]["checked_out"])

  def test_wrong_expected_pin(self):
    self.assertFalse(audit(self.root, self.baseline, "0" * 40)["audit_passed"])

  def test_changed_submodule_pin(self):
    checkout = self.root / "opendbc_repo"
    self.run_git(checkout, "config", "user.email", "test@example.invalid")
    self.run_git(checkout, "config", "user.name", "Audit test")
    (checkout / "initial.txt").write_text("new revision")
    self.run_git(checkout, "add", ".")
    self.run_git(checkout, "commit", "-qm", "new revision")
    self.commit("changed dependency")
    result = self.check()
    self.assertFalse(result["audit_passed"])
    self.assertIn("One or more submodule pins changed.", result["errors"])


if __name__ == "__main__":
  unittest.main()
