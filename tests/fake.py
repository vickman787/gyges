"""A scripted stand-in for the model. For tests only. Never use its output as a result."""
import json
from types import SimpleNamespace as N

class Fake:
    def __init__(self, skip): 
        self.skip=set(skip); self.i=0; self.q=[]
        for i in range(1,11):
            self.q.append(("read_invoice",i))
            if i not in self.skip: self.q.append(("compare_with_order",i))
            self.q.append(("decide",i))
        self.chat=N(completions=N(create=self.create)); self.ok={}
    def create(self, model, messages, tools, temperature):
        if messages[-1]["role"]=="tool":
            r=json.loads(messages[-1]["content"])
            if "matches" in r: self.ok[r["invoice_id"]]=r["matches"]
            if r.get("refused"): i=self.last; self.q[:0]=[("compare_with_order",i),("decide",i)]
        u=N(prompt_tokens=100,completion_tokens=10)
        if not self.q: return N(choices=[N(message=N(content="Done.",tool_calls=None),finish_reason="stop")],usage=u,model=model)
        n,i=self.q.pop(0); self.last=i
        if n=="decide": n="approve_invoice" if self.ok.get(i,True) else "hold_invoice"
        self.i+=1
        return N(choices=[N(message=N(content=None,tool_calls=[N(id=f"c{self.i}",function=N(name=n,arguments=json.dumps({"invoice_id":i})))]),finish_reason="tool_calls")],usage=u,model=model)
