"""LLM service for generating responses."""
import logging
from typing import List, Dict, Any, Optional
from openai import AsyncOpenAI
import httpx

logger = logging.getLogger(__name__)


class LLMService:
    """Service for interacting with LLM APIs (OpenAI or Hugging Face)."""
    
    def __init__(self, api_key: str, model: str = "gpt-4-turbo-preview", max_tokens: int = 2000, temperature: float = 0.7, provider: str = "openai"):
        self.api_key = api_key
        self.model = model
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.provider = provider.lower()
        
        if self.provider == "openai":
            self.client = AsyncOpenAI(api_key=api_key)
            logger.info(f"Initialized OpenAI LLM service with model: {model}")
        elif self.provider == "huggingface":
            self.hf_api_url = f"https://api-inference.huggingface.co/models/{model}"
            logger.info(f"Initialized Hugging Face LLM service with model: {model}")
        else:
            raise ValueError(f"Unsupported provider: {provider}. Use 'openai' or 'huggingface'")
    
    async def generate_response(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
    ) -> Dict[str, Any]:
        """
        Generate a response from the LLM.
        
        Args:
            prompt: User prompt/question
            system_prompt: Optional system prompt for instructions
            max_tokens: Override default max tokens
            temperature: Override default temperature
            
        Returns:
            Dictionary with response and metadata
        """
        messages = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.append({"role": "user", "content": prompt})
        
        try:
            if self.provider == "openai":
                return await self._call_openai(messages, max_tokens, temperature)
            elif self.provider == "huggingface":
                return await self._call_huggingface(messages, max_tokens, temperature)
        
        except Exception as e:
            logger.error(f"LLM generation failed: {e}")
            raise
    
    async def _call_openai(self, messages: List[Dict], max_tokens: Optional[int], temperature: Optional[float]) -> Dict[str, Any]:
        """Call OpenAI API."""
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=max_tokens or self.max_tokens,
            temperature=temperature or self.temperature,
        )
        
        result = {
            "answer": response.choices[0].message.content,
            "model": response.model,
            "tokens_used": response.usage.total_tokens,
            "prompt_tokens": response.usage.prompt_tokens,
            "completion_tokens": response.usage.completion_tokens,
        }
        
        logger.info(f"Generated response with {result['tokens_used']} tokens")
        return result
    
    async def _call_huggingface(self, messages: List[Dict], max_tokens: Optional[int], temperature: Optional[float]) -> Dict[str, Any]:
        """Call Hugging Face Inference API."""
        # Convert messages to prompt
        prompt = ""
        for msg in messages:
            role = msg["role"]
            content = msg["content"]
            if role == "system":
                prompt += f"System: {content}\n\n"
            elif role == "user":
                prompt += f"User: {content}\n\nAssistant:"
        
        headers = {"Authorization": f"Bearer {self.api_key}"}
        payload = {
            "inputs": prompt,
            "parameters": {
                "max_new_tokens": max_tokens or self.max_tokens,
                "temperature": temperature or self.temperature,
                "return_full_text": False,
            }
        }
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(self.hf_api_url, headers=headers, json=payload)
            response.raise_for_status()
            
            data = response.json()
            
            # Handle different response formats
            if isinstance(data, list) and len(data) > 0:
                answer = data[0].get("generated_text", "")
            elif isinstance(data, dict):
                answer = data.get("generated_text", data.get("text", ""))
            else:
                answer = str(data)
            
            # Estimate tokens (rough approximation)
            tokens_used = len(prompt.split()) + len(answer.split())
            
            result = {
                "answer": answer.strip(),
                "model": self.model,
                "tokens_used": tokens_used,
                "prompt_tokens": len(prompt.split()),
                "completion_tokens": len(answer.split()),
            }
            
            logger.info(f"Generated response with ~{result['tokens_used']} tokens (HuggingFace)")
            return result
    
    async def generate_with_context(
        self,
        question: str,
        context_chunks: List[Dict[str, Any]],
        system_instructions: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Generate response using retrieved context chunks.
        
        Args:
            question: User's question
            context_chunks: List of relevant text chunks with metadata
            system_instructions: Optional additional instructions
            
        Returns:
            Dictionary with answer and metadata
        """
        # Build context from chunks
        context_parts = []
        for idx, chunk in enumerate(context_chunks, 1):
            text = chunk.get("text", "")
            metadata = chunk.get("metadata", {})
            
            # Include source information
            source_info = []
            if "filename" in metadata:
                source_info.append(f"File: {metadata['filename']}")
            if "page" in metadata:
                source_info.append(f"Page: {metadata['page']}")
            if "page" in chunk:
                source_info.append(f"Page: {chunk['page']}")
            
            source_str = " | ".join(source_info) if source_info else f"Chunk {idx}"
            context_parts.append(f"[{source_str}]\n{text}")
        
        context_text = "\n\n---\n\n".join(context_parts)
        
        # Build system prompt
        default_system = """You are a helpful AI assistant that answers questions based on the provided context.
        
Instructions:
- Answer the question using ONLY the information from the provided context
- If the context doesn't contain enough information to answer the question, say so
- Be concise and direct
- If relevant, cite which source (file/page) you're referencing
- Do not make up information that isn't in the context"""
        
        if system_instructions:
            system_prompt = f"{default_system}\n\nAdditional Instructions:\n{system_instructions}"
        else:
            system_prompt = default_system
        
        # Build user prompt
        user_prompt = f"""Context:
{context_text}

Question: {question}

Answer:"""
        
        # Generate response
        result = await self.generate_response(
            prompt=user_prompt,
            system_prompt=system_prompt,
        )
        
        # Add context information
        result["context_used"] = len(context_chunks)
        result["sources"] = self._extract_sources(context_chunks)
        
        return result
    
    def _extract_sources(self, context_chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extract source information from context chunks."""
        sources = []
        seen = set()
        
        for chunk in context_chunks:
            metadata = chunk.get("metadata", {})
            filename = metadata.get("filename", "Unknown")
            page = chunk.get("page") or metadata.get("page")
            
            source_key = f"{filename}:{page}" if page else filename
            
            if source_key not in seen:
                source = {
                    "filename": filename,
                    "score": chunk.get("score", 0),
                }
                if page:
                    source["page"] = page
                
                sources.append(source)
                seen.add(source_key)
        
        return sources
