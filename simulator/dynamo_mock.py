"""
Mock de DynamoDB usando dicionário em memória.
Simula operações básicas: put_item, get_item, scan.
"""

class DynamoMock:
    def __init__(self):
        self._tables: dict[str, dict] = {}

    def create_table(self, table_name: str):
        if table_name not in self._tables:
            self._tables[table_name] = {}
        return self

    def put_item(self, table_name: str, key: str, item: dict):
        if table_name not in self._tables:
            raise ValueError(f"Table '{table_name}' not found")
        self._tables[table_name][key] = item

    def get_item(self, table_name: str, key: str) -> dict | None:
        return self._tables.get(table_name, {}).get(key)

    def scan(self, table_name: str) -> list[dict]:
        return list(self._tables.get(table_name, {}).values())