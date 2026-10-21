from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from datetime import date

class SatelliteDataSource(ABC):
    @abstractmethod
    def search(self, bbox: List[float], start_date: date, end_date: date, 
               max_cloud_cover: float = 20.0) -> List[Dict[str, Any]]:
        pass
    
    @abstractmethod
    def get_metadata(self, scene_id: str) -> Dict[str, Any]:
        pass
    
    @property
    @abstractmethod
    def source_name(self) -> str:
        pass
