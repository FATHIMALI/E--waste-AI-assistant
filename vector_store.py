import numpy as np
import pickle
import os
from sentence_transformers import SentenceTransformer

class VectorStore:
    def __init__(self, model_name="all-MiniLM-L6-v2"):
        print(f"🔧 Loading embedding model: {model_name}...")
        self.model = SentenceTransformer(model_name)
        self.index = None
        self.documents = []
        self.metadata = []
        self.dimension = 384
        
    def create_index(self):
        """Create FAISS index"""
        import faiss
        self.index = faiss.IndexFlatL2(self.dimension)
        print("✅ FAISS index created")
        
    def add_documents(self, documents, metadata=None):
        """Add documents to vector store"""
        if self.index is None:
            self.create_index()
        
        print(f"📄 Adding {len(documents)} documents to vector store...")
        
        # Generate embeddings
        embeddings = self.model.encode(documents, show_progress_bar=True)
        
        # Add to index
        self.index.add(np.array(embeddings).astype('float32'))
        
        # Store documents and metadata
        self.documents.extend(documents)
        if metadata:
            self.metadata.extend(metadata)
        else:
            self.metadata.extend([{}] * len(documents))
        
        print(f"✅ Added {len(documents)} documents. Total: {len(self.documents)}")
        
    def search(self, query, k=5):
        """Search for similar documents"""
        if self.index is None or len(self.documents) == 0:
            return []
        
        # Generate query embedding
        query_embedding = self.model.encode([query])
        
        # Search in FAISS
        distances, indices = self.index.search(
            np.array(query_embedding).astype('float32'), min(k, len(self.documents))
        )
        
        # Return results
        results = []
        for i, idx in enumerate(indices[0]):
            if idx != -1 and idx < len(self.documents):
                results.append({
                    'document': self.documents[idx],
                    'score': float(distances[0][i]),
                    'metadata': self.metadata[idx] if idx < len(self.metadata) else {}
                })
        
        return results
    
    def save(self, path):
        """Save index and documents"""
        import faiss
        os.makedirs(path, exist_ok=True)
        
        if self.index:
            faiss.write_index(self.index, f"{path}/index.faiss")
        
        with open(f"{path}/documents.pkl", 'wb') as f:
            pickle.dump((self.documents, self.metadata), f)
        
        print(f"✅ Saved vector store to {path}")
        
    def load(self, path):
        """Load index and documents"""
        import faiss
        try:
            if os.path.exists(f"{path}/index.faiss"):
                self.index = faiss.read_index(f"{path}/index.faiss")
                print(f"✅ Loaded index with {self.index.ntotal} vectors")
            
            if os.path.exists(f"{path}/documents.pkl"):
                with open(f"{path}/documents.pkl", 'rb') as f:
                    self.documents, self.metadata = pickle.load(f)
                print(f"✅ Loaded {len(self.documents)} documents")
            
            return True
        except Exception as e:
            print(f"⚠️ Could not load vector store: {e}")
            return False