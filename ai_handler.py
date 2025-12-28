from sentence_transformers import SentenceTransformer
from typing import List 
from abc import ABC , abstractmethod
import logging
import torch
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim

from transformers import pipeline

model = SentenceTransformer("Qwen/Qwen3-Embedding-0.6B")

logger = logging.getLogger('main')


class BaseAiHandler(ABC):
    
    @abstractmethod
    def chunk_text(self,text:str,chunk_size:int)->List[str]:
        pass

    @abstractmethod
    def get_embedding(self,text_chunk:str)->List[float]:
        pass

    @abstractmethod
    def generate_response(self,prompt:str)->str:
        pass

class ManualHandler(BaseAiHandler):

    def __init__(self):
        logger.info("Zaincjalizowano ManualHandlerAi")
        self.vocabSize = 1000
        self.embeddingDim = 384
        self.embeds = nn.Embedding(self.vocabSize,self.embeddingDim)

        try:
            self.generator = pipeline('text-generation',model="TinyLlama/TinyLlama-1.1B-Chat-v1.0", device_map="auto")

        except Exception as e:
            self.logger.warning(f"Nie udało się załadować modelu generatywnego: {e}")
            self.generator = None

    def chunk_text(self,text:str,chunk_size:int)->List[str]:
        if not text: return[]

        return [text[i:i+chunk_size] for i in range(0,len(text),chunk_size)]
    
    def get_embedding(self,text_chunk:str):

        chunk_vector = torch.zeros(self.embeddingDim)
        count =0
        words = text_chunk.split()
        print(words)

        for word in words:
            word_idx = abs(hash(word)) % self.vocabSize
            lookup_tensor = torch.tensor([word_idx],dtype=torch.long)
            word_embed = self.embeds(lookup_tensor)
            chunk_vector += word_embed.squeeze()
            count += 1
            
        if count > 0:
            chunk_vector /= count

        return chunk_vector.tolist()
    
    def generate_response(self, prompt):
        print("--- DEBUG: PROMPT WYSYŁANY DO AI ---")
        print(prompt)
        print("--- KONIEC DEBUGU ---")
        
        return "Tutaj będzie odpowiedź AI (na razie to atrapa)."
        

class ProfessionalHandler(BaseAiHandler):
    def __init__(self,model_name  ="Qwen/Qwen3-Embedding-0.6B"):
        logger.info(f"Uruchamiam model {model_name}")
        try:
            self.model = SentenceTransformer(model_name,trust_remote_code=True)
            logger.info("Model załadowany")
        except Exception as e:
            logger.error(f'Wystąpił błąd podczas ładowania : {e}')
        
        try:
            self.generator = pipeline('text-generation',model="TinyLlama/TinyLlama-1.1B-Chat-v1.0", device_map="auto")

        except Exception as e:
            logger.warning(f"Nie udało się załadować modelu generatywnego: {e}")
            self.generator = None

    def chunk_text(self, text: str, chunk_size: int = 500) -> List[str]:
        if not text: return []
        return [text[i:i + chunk_size] for i in range(0, len(text), chunk_size)]
    
    def get_embedding(self, text_chunk)->List[str]:
        if not self.model : return []
        return self.model.encode(text_chunk).tolist()
    
    def generate_response(self, prompt)->str:
        
        if not self.generator:
            logger.error("Błąd: Model generatywny nie jest załadowany.")
        
        output = self.generator(prompt, max_new_tokens=256, do_sample=True, temperature=0.7)

        full_text = output[0]['generated_text']

        response_only = full_text.replace(prompt,"").strip()
        
        return response_only

class AiFactory:

    @staticmethod
    def getHandler(mode="manual"):
        if mode == "manual":
            return ManualHandler()
        elif mode=="pro":
            return ProfessionalHandler()
        elif mode =='light':
            return ProfessionalHandler("sentence-transformers/all-MiniLM-L6-v2")
        else:
            raise ValueError("Nieznany tryb")


if __name__ == '__main__':

    logging.basicConfig(level=logging.INFO)
    
    text = "Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry's standard dummy text ever since the 1500s, when an unknown printer took a galley of type and scrambled it to make a type specimen book. It has survived not only five centuries, but also the leap into electronic typesetting, remaining essentially unchanged. It was popularised in the 1960s with the release of Letraset sheets containing Lorem Ipsum passages, and more recently with desktop publishing software like Aldus PageMaker including versions of Lorem Ipsu"
    
    print("\n--- TEST MANUALNY ---")
    manual = AiFactory.getHandler("manual")
    chunks = manual.chunk_text(text, 100)
    print(f"Podział na kawałki: {chunks}") 
    vec = manual.get_embedding(chunks[0])
    print(f"Wektor (Manual): {vec[:5]}...")


    print("\n--- TEST PRO (Qwen) ---")
    pro = AiFactory.getHandler("pro") 
    if pro.model:
        vec_pro = pro.get_embedding("To jest test modelu Qwen.")
        print(f"Wektor (Pro): {vec_pro[:5]}...")
        print(f"Długość wektora: {len(vec_pro)}")

    