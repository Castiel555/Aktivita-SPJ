import requests
import ast
import operator as op
from typing import List, Dict, Any
from .config import ARXIV_MAX_RESULTS

class Tools:
    def __init__(self, hybrid_retriever=None, reranker=None):
        self.retriever = hybrid_retriever
        self.reranker = reranker

    def search_kb(self, query: str) -> List[Dict[str, Any]]:
        if not self.retriever:
            return []
        chunks = self.retriever.retrieve(query)
        if self.reranker:
            chunks = self.reranker.rerank(query, chunks)
        return chunks

    def calculator(self, expr: str) -> str:
        # Safe calculator using ast
        operators = {
            ast.Add: op.add, ast.Sub: op.sub, ast.Mult: op.mul,
            ast.Div: op.truediv, ast.Pow: op.pow, ast.BitXor: op.xor,
            ast.USub: op.neg
        }

        def eval_expr(node):
            if isinstance(node, ast.Num):
                return node.n
            elif isinstance(node, ast.BinOp):
                return operators[type(node.op)](eval_expr(node.left), eval_expr(node.right))
            elif isinstance(node, ast.UnaryOp):
                return operators[type(node.op)](eval_expr(node.operand))
            else:
                raise TypeError(node)

        try:
            result = eval_expr(ast.parse(expr, mode='eval').body)
            return str(result)
        except Exception as e:
            return f"Error: {str(e)}"

    def external_search(self, query: str) -> List[Dict[str, Any]]:
        # arXiv API search
        url = f"http://export.arxiv.org/api/query?search_query=all:{query}&start=0&max_results={ARXIV_MAX_RESULTS}"
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                # Basic XML parsing for demo purposes
                # In a real app, use a proper XML parser
                from xml.etree import ElementTree
                root = ElementTree.fromstring(response.content)
                results = []
                for entry in root.findall('{http://www.w3.org/2005/Atom}entry'):
                    results.append({
                        "title": entry.find('{http://www.w3.org/2005/Atom}title').text.strip(),
                        "summary": entry.find('{http://www.w3.org/2005/Atom}summary').text.strip(),
                        "url": entry.find('{http://www.w3.org/2005/Atom}id').text.strip()
                    })
                return results
            return []
        except Exception as e:
            return [{"error": f"Failed to connect to arXiv: {str(e)}"}]
