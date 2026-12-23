import unittest,sys,tempfile,shutil,copy
from pathlib import Path
from model import Model
import gate
class Controls(unittest.TestCase):
    def test_out_of_order(self):
        with self.assertRaises(ValueError):Model().step('x','verified','a')
    def test_unknown(self):
        m=Model()
        for e in ('reserve','dispatch','lost','missing','conflict','restart','unsigned'):m.step('x',e)
        self.assertEqual(m.states['x'],'UNKNOWN')
        with self.assertRaises(ValueError):m.step('x','dispatch')
    def test_claim(self):
        for a,b in [('x','y'),('y','x')]:
            m=Model()
            for n in (a,b):
                for e in ('reserve','dispatch','reply'):m.step(n,e)
            for _ in range(2):self.assertEqual(m.step(a,'verified','e'),'CONFIRMED')
            self.assertEqual(m.step(b,'verified','e'),'UNKNOWN')
    def test_evidence(self):
        root=Path(__file__).resolve().parents[1]/'evidence'
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'fixture'
            shutil.copytree(root/'effect',p)
            log=root/'effect.log'
            r=gate.collect(p,log,0)
            self.assertTrue(gate.verify(r,p,log))
            self.assertFalse(gate.verify(gate.collect(p,log,1),p,log))
            for k,v in [('schema','unknown'),('revision','0'*40),('mandatory',[]),('exit',False)]:
                self.assertFalse(gate.verify(dict(r,**{k:v}),p,log))
            for v in ['BLOCKED','FAIL','INDETERMINATE','SKIPPED']:
                x=copy.deepcopy(r)
                x['mandatory'][1]['outcome']=v
                self.assertFalse(gate.verify(x,p,log))
            (p/'core/python.json').write_bytes(b'{}')
            self.assertFalse(gate.verify(r,p,log))
    def test_duplicate(self):
        with self.assertRaises(ValueError):gate.unique([('a',1),('a',1)])
if __name__=='__main__':unittest.main()
