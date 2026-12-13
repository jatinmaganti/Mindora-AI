"""
Vector Store Module

Manages FAISS-based vector storage for document embeddings.
Uses Sentence-BERT for text embedding and FAISS for similarity search.
"""

import os
import json
import faiss
import numpy as np

from sentence_transformers import SentenceTransformer
from typing import List, Tuple, Optional


class VectorStore:

    def __init__(
        self,
        model_name: str = 'all-MiniLM-L6-v2',
        index_path: str = 'vector_store'
    ):
        self.model_name = model_name
        self.index_path = index_path
        self.metadata_path = f"{index_path}_metadata.json"

        print("Loading Sentence Transformer model...")

        # Disable low-memory loading to avoid meta tensor errors.
        self.embedding_model = SentenceTransformer(
            model_name,
            device="cpu",
            model_kwargs={"low_cpu_mem_usage": False}
        )

        print("Sentence Transformer model loaded successfully!")

        self.dimension = self.embedding_model.get_sentence_embedding_dimension()

        self.index = faiss.IndexFlatIP(self.dimension)

        self.documents = []
        self.document_metadata = []

        self._load_index()

    def _load_index(self):
        """Load existing FAISS index and metadata."""

        try:
            if os.path.exists(f"{self.index_path}.index"):
                print(f"Loading FAISS index from {self.index_path}.index")

                self.index = faiss.read_index(
                    f"{self.index_path}.index"
                )

                print(f"FAISS index loaded with {self.index.ntotal} vectors")

            if os.path.exists(self.metadata_path):
                print(f"Loading metadata from {self.metadata_path}")

                with open(self.metadata_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                    self.documents = data.get('documents', [])
                    self.document_metadata = data.get('metadata', [])

                print(
                    f"Loaded {len(self.documents)} existing documents"
                )

            else:
                print("Metadata file not found. Starting with empty metadata.")

        except Exception as e:
            print(f"Could not load existing index: {str(e)}")
            raise RuntimeError(
                "Failed to load the existing vector store. "
                "Existing files have not been deleted."
            ) from e

    def _save_index(self):
        """Save FAISS index and metadata."""

        try:
            print(
                f"Saving FAISS index with {self.index.ntotal} vectors"
            )

            faiss.write_index(
                self.index,
                f"{self.index_path}.index"
            )

            metadata = {
                'documents': self.documents,
                'metadata': self.document_metadata
            }

            with open(self.metadata_path, 'w', encoding='utf-8') as f:
                json.dump(
                    metadata,
                    f,
                    ensure_ascii=False,
                    indent=2
                )

            print("Vector store saved successfully")

        except Exception as e:
            print(f"Error saving vector store: {str(e)}")
            raise

    def add_documents(
        self,
        texts: List[str],
        metadata: Optional[List[dict]] = None
    ):
        """Add document chunks to the vector store."""

        if not texts:
            return

        print(f"Generating embeddings for {len(texts)} chunks...")

        embeddings = self.embedding_model.encode(
            texts,
            convert_to_tensor=False
        )

        embeddings = np.asarray(
            embeddings,
            dtype=np.float32
        )

        faiss.normalize_L2(embeddings)

        print(f"Adding {len(embeddings)} embeddings to FAISS")

        self.index.add(embeddings)

        self.documents.extend(texts)

        if metadata:
            self.document_metadata.extend(metadata)
        else:
            start_index = len(self.documents) - len(texts)

            default_metadata = [
                {
                    'source': f'document_{i}',
                    'chunk_id': i
                }
                for i in range(start_index, len(self.documents))
            ]

            self.document_metadata.extend(default_metadata)

        self._save_index()

        print(
            f"Successfully added {len(texts)} documents. "
            f"Total: {len(self.documents)}"
        )

    def search(
        self,
        query: str,
        k: int = 5
    ) -> List[Tuple[str, float, dict]]:
        """Search for similar document chunks."""

        print(f"Searching for: {query}")

        if not self.documents:
            print("No documents available")
            return []

        query_embedding = self.embedding_model.encode(
            [query],
            convert_to_tensor=False
        )

        query_embedding = np.asarray(
            query_embedding,
            dtype=np.float32
        )

        faiss.normalize_L2(query_embedding)

        search_k = min(k, self.index.ntotal)

        if search_k == 0:
            return []

        similarities, indices = self.index.search(
            query_embedding,
            search_k
        )

        results = []

        for similarity, idx in zip(
            similarities[0],
            indices[0]
        ):
            if 0 <= idx < len(self.documents):

                text = self.documents[idx]

                metadata = (
                    self.document_metadata[idx]
                    if idx < len(self.document_metadata)
                    else {}
                )

                results.append(
                    (text, float(similarity), metadata)
                )

        print(f"Returning {len(results)} search results")

        return results

    def get_document_count(self) -> int:
        """Return total document count."""

        return len(self.documents)

    def clear(self):
        """Clear all documents from the vector store."""

        self.index = faiss.IndexFlatIP(self.dimension)
        self.documents = []
        self.document_metadata = []

        self._save_index()

        print("Vector store cleared")

    def get_stats(self) -> dict:
        """Return vector store statistics."""

        return {
            'total_documents': len(self.documents),
            'embedding_dimension': self.dimension,
            'model_name': self.model_name,
            'index_size': self.index.ntotal
        }