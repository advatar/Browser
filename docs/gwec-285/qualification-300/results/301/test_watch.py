from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from watch import snapshot

class WatchTests(unittest.TestCase):
    def test_partial(self):
        with TemporaryDirectory() as temp:
            path=Path(temp)/'positive/feed-mcp_control'
            path.mkdir(parents=True)
            (path/'native.json').touch()
            (path/'receiver.log').write_text('expired synthetic-sensitive-detail')
            data=snapshot(Path(temp))
            self.assertEqual(data['positive/feed-mcp_control'],['native.json'])
            self.assertEqual(data['positive/feed-mcp_control/receiver.log']['tags'],['expired'])
            self.assertNotIn('synthetic-sensitive-detail',str(data))

if __name__=='__main__':unittest.main()
