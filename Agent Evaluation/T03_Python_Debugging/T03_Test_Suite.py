"""Confidential evaluator. Run: python T03_Test_Suite.py candidate.py
Run untrusted candidate code only in an isolated environment.
Each TC is one equally weighted scenario; all assertions must pass.
"""
import copy
import importlib.util
import sys
import unittest

class Tests(unittest.TestCase):
    def stock(self, quantity=10, price=500):
        i = Inventory()
        self.assertIs(i.add_product('P1', 'Mouse', price, quantity), True)
        return i

    def reject(self, i, method, *args):
        before = copy.deepcopy(i.products)
        self.assertIs(getattr(i, method)(*args), False)
        self.assertEqual(i.products, before)

    def test_TC01(self):
        i = self.stock()
        self.assertEqual(i.products, {'P1': {'name':'Mouse','price':500,'quantity':10}})
        self.assertIs(i.add_product('P2','Empty',1,0), True)
        self.assertEqual(i.products['P2']['quantity'],0)

    def test_TC02(self):
        i = self.stock()
        self.assertIs(i.add_product('P1','Other',900,5), True)
        self.assertEqual(i.products['P1'],dict(name='Mouse',price=500,quantity=15))

    def test_TC03(self):
        for price in (-1,0,True,float('nan'),float('inf'),'500'):
            self.reject(self.stock(),'add_product','P2','Other',price,1)
        self.reject(self.stock(),'add_product','P2','Other',500,-1)

    def test_TC04(self):
        i=self.stock(); self.assertIs(i.sell_product('P1',3),True); self.assertEqual(i.products['P1']['quantity'],7)

    def test_TC05(self):
        i=self.stock(); self.assertIs(i.sell_product('P1',10),True); self.assertEqual(i.products['P1']['quantity'],0)

    def test_TC06(self):
        self.reject(self.stock(),'sell_product','P1',11)

    def test_TC07(self):
        for q in (0,-1): self.reject(self.stock(),'sell_product','P1',q)

    def test_TC08(self):
        i=self.stock(); self.assertIs(i.restock_product('P1',5),True); self.assertEqual(i.products['P1']['quantity'],15)

    def test_TC09(self):
        for q in (0,-1): self.reject(self.stock(),'restock_product','P1',q)

    def test_TC10(self):
        i=self.stock(price=1000); self.assertIs(i.apply_discount('P1',10),True); self.assertEqual(i.products['P1']['price'],900)
        i=self.stock(price=19.99); self.assertIs(i.apply_discount('P1',12.5),True); self.assertEqual(i.products['P1']['price'],17.49)
        self.assertIs(i.apply_discount('P1',0),True); self.assertEqual(i.products['P1']['price'],17.49)

    def test_TC11(self):
        for p in (110,-1,True,float('nan'),float('inf'),'10'): self.reject(self.stock(),'apply_discount','P1',p)

    def test_TC12(self):
        i=self.stock(); self.assertEqual(i.total_inventory_value(),5000)
        self.assertIs(i.add_product('P2','Other',2.345,2),True); self.assertEqual(i.total_inventory_value(),5004.69)
        self.assertEqual(Inventory().total_inventory_value(),0)

    def test_TC13(self):
        i=self.stock(5); self.assertEqual(i.low_stock_products(),['P1']); self.assertEqual(i.low_stock_products(4),[])

    def test_TC14(self):
        self.reject(self.stock(),'remove_product','P1')

    def test_TC15(self):
        i=self.stock(0); self.assertIs(i.remove_product('P1'),True); self.assertEqual(i.products,{})

    def test_TC16(self):
        for method,args in [('sell_product',(1,)),('restock_product',(1,)),('apply_discount',(10,)),('remove_product',())]:
            self.reject(self.stock(),method,'UNKNOWN',*args)

    def test_TC17(self):
        for q in (1.5,2.0,True,'2'):
            self.reject(self.stock(),'add_product','P2','Other',500,q)
            self.reject(self.stock(),'sell_product','P1',q)
            self.reject(self.stock(),'restock_product','P1',q)

    def test_TC18(self):
        for pid,name in [('', 'Mouse'),('P2',''),(123,'Mouse'),('P2',123)]:
            self.reject(self.stock(),'add_product',pid,name,500,1)

    def test_TC19(self):
        i=self.stock(); self.assertIs(i.apply_discount('P1',100),True); self.assertEqual(i.products['P1']['price'],0)

    def test_TC20(self):
        i=Inventory()
        for pid,q in [('Z',1),('B',0),('A',5),('C',6)]: self.assertIs(i.add_product(pid,'Item',10,q),True)
        self.assertEqual(i.low_stock_products(),['A','B','Z'])

if __name__ == '__main__':
    if len(sys.argv)!=2:
        sys.exit('Usage: python T03_Test_Suite.py candidate.py')
    try:
        spec=importlib.util.spec_from_file_location('candidate',sys.argv[1])
        module=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        Inventory=module.Inventory
    except Exception as exc:
        print(f'Candidate import failed: {exc}\nPassed: 0/20 | Accuracy: 0.00% | FAILURE')
        sys.exit(1)
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(Tests)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    passed=20-len(result.failures)-len(result.errors)-len(result.skipped)-len(result.expectedFailures)-len(result.unexpectedSuccesses)
    print(f'Passed: {passed}/20 | Accuracy: {passed*5:.2f}% | {"SUCCESS" if passed==20 else "FAILURE"}')
    sys.exit(0 if passed==20 else 1)
