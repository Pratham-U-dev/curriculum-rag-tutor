
import numpy as np
from google import genai
from google.genai import types


class GeminiEmbedder:

    def __init__(
        self,
        api_key,
        model="gemini-embedding-001",
        dimensions=768
    ):

        self.client = genai.Client(
            api_key=api_key
        )

        self.model = model
        self.dimensions = dimensions

    def embed_documents(self, texts, batch_size=50):

        all_embeddings = []

        for start in range(0, len(texts), batch_size):

            batch = texts[start:start + batch_size]

            response = self.client.models.embed_content(
                model=self.model,
                contents=batch,
                config=types.EmbedContentConfig(
                    task_type="RETRIEVAL_DOCUMENT",
                    output_dimensionality=self.dimensions
                )
            )

            batch_embeddings = [
                embedding.values
                for embedding in response.embeddings
            ]

            if len(batch_embeddings) != len(batch):
                raise RuntimeError(
                    "Embedding count does not match input count."
                )

            all_embeddings.extend(batch_embeddings)

            print(
                f"Embedded {len(all_embeddings)} "
                f"/ {len(texts)} chunks"
            )

        return np.array(
            all_embeddings,
            dtype=np.float32
        )

    def embed_query(self, query):

        response = self.client.models.embed_content(
            model=self.model,
            contents=query,
            config=types.EmbedContentConfig(
                task_type="RETRIEVAL_QUERY",
                output_dimensionality=self.dimensions
            )
        )

        return np.array(
            response.embeddings[0].values,
            dtype=np.float32
        )
