"""
Embedding generation using Transformer models
"""
import torch
import numpy as np
from typing import List, Union, Optional
from transformers import AutoTokenizer, AutoModel
from sentence_transformers import SentenceTransformer
from loguru import logger
import config.config as cfg


class EmbeddingGenerator:
    """Generate embeddings using transformer models"""
    
    def __init__(
        self,
        model_name: str = None,
        use_sentence_transformers: bool = True,
        device: str = None
    ):
        """
        Initialize embedding generator
        
        Args:
            model_name: Name of the model to use
            use_sentence_transformers: Use sentence-transformers library
            device: Device to use (cuda/cpu)
        """
        self.model_name = model_name or cfg.MODEL_NAME
        self.use_sentence_transformers = use_sentence_transformers
        
        # Set device
        if device is None:
            self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        else:
            self.device = device
        
        logger.info(f"Initializing embedding generator with {self.model_name} on {self.device}")
        
        # Load model
        if use_sentence_transformers:
            self.model = SentenceTransformer(self.model_name)
            self.model.to(self.device)
            self.tokenizer = None
        else:
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = AutoModel.from_pretrained(self.model_name)
            self.model.to(self.device)
            self.model.eval()
        
        logger.success(f"Loaded model: {self.model_name}")
    
    def encode(
        self,
        texts: Union[str, List[str]],
        batch_size: int = 32,
        max_length: int = None,
        show_progress: bool = False
    ) -> np.ndarray:
        """
        Generate embeddings for text(s)
        
        Args:
            texts: Single text or list of texts
            batch_size: Batch size for encoding
            max_length: Maximum sequence length
            show_progress: Show progress bar
            
        Returns:
            Numpy array of embeddings
        """
        if isinstance(texts, str):
            texts = [texts]
        
        max_length = max_length or cfg.MAX_SEQUENCE_LENGTH
        
        logger.info(f"Encoding {len(texts)} texts")
        
        if self.use_sentence_transformers:
            embeddings = self.model.encode(
                texts,
                batch_size=batch_size,
                show_progress_bar=show_progress,
                convert_to_numpy=True
            )
        else:
            embeddings = self._encode_with_transformers(
                texts, batch_size, max_length
            )
        
        logger.success(f"Generated embeddings with shape: {embeddings.shape}")
        return embeddings
    
    def _encode_with_transformers(
        self,
        texts: List[str],
        batch_size: int,
        max_length: int
    ) -> np.ndarray:
        """
        Encode texts using transformers library
        
        Args:
            texts: List of texts
            batch_size: Batch size
            max_length: Maximum sequence length
            
        Returns:
            Numpy array of embeddings
        """
        all_embeddings = []
        
        with torch.no_grad():
            for i in range(0, len(texts), batch_size):
                batch_texts = texts[i:i + batch_size]
                
                # Tokenize
                encoded = self.tokenizer(
                    batch_texts,
                    padding=True,
                    truncation=True,
                    max_length=max_length,
                    return_tensors='pt'
                )
                
                # Move to device
                encoded = {k: v.to(self.device) for k, v in encoded.items()}
                
                # Get embeddings
                outputs = self.model(**encoded)
                
                # Mean pooling
                embeddings = self._mean_pooling(
                    outputs.last_hidden_state,
                    encoded['attention_mask']
                )
                
                all_embeddings.append(embeddings.cpu().numpy())
        
        return np.vstack(all_embeddings)
    
    def _mean_pooling(self, hidden_states: torch.Tensor, attention_mask: torch.Tensor) -> torch.Tensor:
        """
        Perform mean pooling on hidden states
        
        Args:
            hidden_states: Model hidden states
            attention_mask: Attention mask
            
        Returns:
            Pooled embeddings
        """
        # Expand mask
        mask_expanded = attention_mask.unsqueeze(-1).expand(hidden_states.size()).float()
        
        # Sum embeddings
        sum_embeddings = torch.sum(hidden_states * mask_expanded, dim=1)
        sum_mask = torch.clamp(mask_expanded.sum(dim=1), min=1e-9)
        
        return sum_embeddings / sum_mask
    
    def compute_similarity(
        self,
        embeddings1: np.ndarray,
        embeddings2: np.ndarray,
        metric: str = 'cosine'
    ) -> np.ndarray:
        """
        Compute similarity between embeddings
        
        Args:
            embeddings1: First set of embeddings
            embeddings2: Second set of embeddings
            metric: Similarity metric ('cosine' or 'dot')
            
        Returns:
            Similarity scores
        """
        if metric == 'cosine':
            # Normalize embeddings
            emb1_norm = embeddings1 / np.linalg.norm(embeddings1, axis=1, keepdims=True)
            emb2_norm = embeddings2 / np.linalg.norm(embeddings2, axis=1, keepdims=True)
            
            # Compute cosine similarity
            similarity = np.sum(emb1_norm * emb2_norm, axis=1)
        elif metric == 'dot':
            # Dot product
            similarity = np.sum(embeddings1 * embeddings2, axis=1)
        else:
            raise ValueError(f"Unknown metric: {metric}")
        
        return similarity


def generate_embeddings_for_dataset(
    texts: List[str],
    model_name: str = None,
    batch_size: int = 32
) -> np.ndarray:
    """
    Convenience function to generate embeddings for a list of texts
    
    Args:
        texts: List of texts
        model_name: Model name to use
        batch_size: Batch size for encoding
        
    Returns:
        Numpy array of embeddings
    """
    generator = EmbeddingGenerator(model_name=model_name)
    embeddings = generator.encode(texts, batch_size=batch_size, show_progress=True)
    return embeddings
