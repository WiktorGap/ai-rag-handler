import requests
from datetime import datetime
import time
from config import Logger
import logging
from models import WebsiteResponse
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from typing import List , Optional

logger =logging.getLogger('main')

class WebsiteMonitor:
    def __init__(self,url:str = None):
        self.url = url
        self.timeout = 10
        self.status_code = 0

        self.headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        
  
    def check_webiste(self)->tuple[int, float,str,list] | None:

       
        startTime = datetime.now()   
        content=""
        found_links = []
   
        try:

            response = requests.get(self.url,headers=self.headers,timeout=self.timeout)
            self.status_code = response.status_code

            if self.status_code ==200:

                soup = BeautifulSoup(response.text, "html.parser")

                for script in soup(["script", "style", "nav", "footer", "header", "meta", "noscript"]):
                    script.extract()

                content = soup.get_text(separator=' ',strip=True)

                tags = soup.find_all("a",href=True)
                for tag in tags:

                    address = tag["href"]
                    full_url = urljoin(self.url,address)
                    
                    if full_url.startswith('http'):
                        found_links.append(full_url)
                    
                found_links = list(set(found_links))

                logger.info(f"Pobrano {len(content)} znaków i {len(found_links)} linków z {self.url}")
                
        except requests.RequestException as e:
            logger.error(f"Wystąpił błąd:{e}  dla urL: {self.url} :  status_code:{self.status_code}")
            return None
        except Exception as e:
            logger.error(f"Błąd parsowania BeautifulSoup dla {self.url}: {e}")
        
        endTime = datetime.now()
        duration = (endTime - startTime).total_seconds()
        return self.status_code, duration, content, found_links
        
    def makeResponseObject(self)->WebsiteResponse:
        result_data = self.check_webiste()
        if result_data is not None:
            status_code, duration, content, links = result_data
            result = WebsiteResponse(
                url=self.url,
                statusCode=status_code,
                checkedTime=datetime.now(),
                duration=duration,
                content=content, 
                links=links      
            )
            return result
        else:
            logger.error("Błąd przy tworzeniu obiekru")
            return None



     
        # end = time.now()
        # duration = start - end
        # print(duration)


if __name__ == '__main__':
    from config import Logger
    l = Logger()
    l.setupLogger('logi')
    

    monitor = WebsiteMonitor('https://www.python.org/')
    obj = monitor.makeResponseObject()
    
    if obj:
        print(f"\nURL: {obj.url}")
        print(f"Status: {obj.statusCode}")
        print(f"Czas: {obj.duration:.2f}s")
        print(f"Znaleziono linków: {len(obj.links)}")
        print(f"Początek treści: {obj.content[:200]}...") 