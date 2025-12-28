import sqlite3
from config import Logger
import os
from pathlib import Path
import logging
from models import WebsiteResponse
from ai_handler import AiFactory
import json
from monitor import WebsiteMonitor
import numpy as np
from numpy.linalg import norm
from transformers import pipeline


class DatabaseHandler:
    def __init__(self, dbName: str, loggerFolderName: str = None):
        self.cwd = os.getcwd()
        self.dbName = dbName + '.sqlite3'
        self.pathToDb = Path(self.cwd) / self.dbName

       
        self.logger = logging.getLogger('main')
        if not self.logger.handlers:
            logging.basicConfig(level=logging.INFO)

    def _getCon(self):
       return sqlite3.connect(self.pathToDb)
    
    def create_tables(self):
        try:
            with self._getCon() as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS monitor_logs (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        url TEXT NOT NULL,
                        status_code INTEGER,
                        response_time REAL,
                        checked_at TEXT,
                        website_content TEXT
                    );
                """)

                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS rag_chunks (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        log_id INTEGER,  
                        chunk_text TEXT, 
                        embedding_json TEXT, 
                        FOREIGN KEY(log_id) REFERENCES monitor_logs(id)
                    );
                """)
                self.logger.info("Tabele bazy danych zweryfikowane/utworzone.")
        except sqlite3.Error as e:
            self.logger.error(f"Błąd SQL podczas tworzenia tabel: {e}")

    def insert_result(self, result: WebsiteResponse) -> int | None:
        try:
            with self._getCon() as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                INSERT INTO monitor_logs (url, status_code, response_time, checked_at, website_content) 
                VALUES (?, ?, ?, ?, ?)
                """, (result.url, result.statusCode, result.duration, result.formattedTime, result.content))

                conn.commit()
                self.logger.info(f"Zapisano log dla: {result.url}")
                return cursor.lastrowid 
                
        except sqlite3.Error as e:
            self.logger.error(f"Błąd zapisu insert_result: {e}")
            return None

    def insert_rag_chunks(self, log_id, mode="pro"):
        try:
       
            handlerAi = AiFactory.getHandler(mode) 
        except Exception as e:
            self.logger.error(f"Nie udało się załadować AI: {e}")
            return

        try:
            with self._getCon() as conn:
                cursor = conn.cursor()
                
                cursor.execute("SELECT website_content FROM monitor_logs WHERE id = ?", (log_id,))
                row = cursor.fetchone()

                if not row or not row[0]:
                    self.logger.warning(f"Dla log_id={log_id} brak treści do przetworzenia.")
                    return
                
                text = row[0]

                chunks = handlerAi.chunk_text(text, chunk_size=500)
                saved_count = 0

                for chunk in chunks:
                    if len(chunk.strip()) < 50:
                        self.logger.debug("Pominięto zbyt krótki kawałek")
                        continue
                    else:
                        vector = handlerAi.get_embedding(chunk)

                        if vector:
                            vector_json = json.dumps(vector) 

                            cursor.execute("""
                                INSERT INTO rag_chunks (log_id, chunk_text, embedding_json) 
                                VALUES (?, ?, ?)
                            """, (log_id, chunk, vector_json))

                            saved_count += 1
                
                conn.commit()
                self.logger.info(f"RAG: Zapisano {saved_count} wektorów dla log_id={log_id}.")

        except sqlite3.Error as e:
            self.logger.error(f"Błąd SQL RAG: {e}")
        except Exception as e:
            self.logger.error(f"Inny błąd RAG: {e}")


    def cosine_similarity(self,query,dbChunk):
        a = np.array(query)
        b = np.array(dbChunk)
        return np.dot(a, b) / (norm(a) * norm(b))
    
    def search_rag(self,question_vextor,limit=3):
        scores= []
        try:
            with self._getCon() as conn:
                curosor = conn.cursor()
                curosor.execute("SELECT chunk_text ,embedding_json FROM rag_chunks")
                rows = curosor.fetchall()

                for row in rows:
                    vector = json.loads(row[1])
                    similarity = self.cosine_similarity(question_vextor,vector)
                    scores.append((similarity, row[0]))
                
                scores.sort(key=lambda x: x[0],reverse=True)
              
                return [(x[1],x[0]) for x in scores[:limit]]
        except sqlite3.Error as e:
            self.logger.error(f"Błąd SQL {e}")
            return []
        except Exception as e:
           self.logger.error(f"Błąd {e}")
           return []
        

    def showContent(self):
        try:
            with self._getCon() as conn:
                cursor = conn.cursor()
                print("\n--- ZAWARTOŚĆ MONITOR_LOGS ---")
                cursor.execute("SELECT id, url, status_code, length(website_content) FROM monitor_logs")
                for row in cursor.fetchall():
                    print(f"ID: {row[0]}, URL: {row[1]}, Status: {row[2]}, Długość treści: {row[3]}")
                
                print("\n--- ZAWARTOŚĆ RAG_CHUNKS ---")
                cursor.execute("SELECT id, log_id, chunk_text FROM rag_chunks LIMIT 5")
                for row in cursor.fetchall():
                    print(f"RAG ID: {row[0]}, Log ID: {row[1]}, Fragment: {row[2][:50]}...")

        except sqlite3.Error as e:
            self.logger.error(f"Błąd {e}")



if __name__ == "__main__":
    from datetime import datetime
    

    print("1. Inicjalizacja bazy...")
    if os.path.exists("test_baza.sqlite3"):
        os.remove("test_baza.sqlite3") 
        
    db = DatabaseHandler('test_baza', 'logi')
    db.create_tables()

    monitor = WebsiteMonitor('https://docs.pytorch.org/tutorials/beginner/nlp/word_embeddings_tutorial.html')
    obj = monitor.makeResponseObject()


 

    print("\n2. Zapisywanie logu...")
    new_id = db.insert_result(obj)
    print(f"Utworzono wpis w monitor_logs o ID: {new_id}")


    if new_id:
        print("\n3. Przetwarzanie RAG (AI)...")
        db.insert_rag_chunks(log_id=new_id, mode="manual") 

    print("\n4. Sprawdzenie zawartości bazy:")
    db.showContent()