from dataclasses import dataclass , field
from datetime import datetime
from typing import Optional, List

@dataclass
class WebsiteResponse(object):
    url : str 
    statusCode : int 
    checkedTime: datetime
    duration: float
  

    content: Optional[str] = None
    
    # List[str] = Lista napisów. Domyślnie pusta lista [].
    # field(default_factory=list) to bezpieczny sposób tworzenia pustej listy w dataclass.
    links: List[str] = field(default_factory=list)

    @property
    def formattedTime(self)->str:
        # self.duration = str(self.duration)
        return self.checkedTime.strftime("%Y-%m-%d %H:%M:%S")
    
    @property
    def formattedDuration(self)->str:
        return f"{self.duration:.4f}"
    
    def __str__(self):
        return f"[{self.formattedTime}] {self.url} - Status: {self.statusCode} ({self.formattedTime}s   Duration: {self.formattedDuration})"
  

if __name__ == "__main__":
    wynik = WebsiteResponse(
        url="https://google.com",
        statusCode=200,
        checkedTime=datetime.now(),
    )
    print(f"Data sformatowana: {wynik.formattedTime}")
    print(wynik)