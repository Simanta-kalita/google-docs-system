# from cassandra.cluster import Cluster
from app.models.document import EditPayload
from typing import List

# Mock Cassandra Table for local development
_mock_cassandra_edits = {}

class CassandraRepository:
    def __init__(self):
        # In production:
        # cluster = Cluster(['127.0.0.1']) # Or your managed Cassandra nodes
        # self.session = cluster.connect('docs_keyspace')
        pass

    async def save_edit(self, document_id: str, edit: EditPayload) -> bool:
        # Production:
        # query = "INSERT INTO document_edits (document_id, timestamp, user_id, delta) VALUES (%s, %s, %s, %s)"
        # self.session.execute_async(query, (document_id, edit.timestamp, edit.user_id, str(edit.delta)))
        
        if document_id not in _mock_cassandra_edits:
            _mock_cassandra_edits[document_id] = []
        _mock_cassandra_edits[document_id].append(edit.dict())
        return True

    async def get_edits(self, document_id: str) -> List[dict]:
        # Production:
        # query = "SELECT * FROM document_edits WHERE document_id = %s ORDER BY timestamp ASC"
        # rows = self.session.execute(query, (document_id,))
        # return [row for row in rows]
        
        return _mock_cassandra_edits.get(document_id, [])
        
    async def clear_edits(self, document_id: str):
        # Called by the Compaction Worker once merged into S3
        if document_id in _mock_cassandra_edits:
            del _mock_cassandra_edits[document_id]

cql_repo = CassandraRepository()