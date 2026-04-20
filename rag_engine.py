from .data_loader import DataLoader
from .vector_store import VectorStore
from .models import EwasteResponse
from .output_formatter import OutputFormatter
import pandas as pd
from typing import Dict, List
from .models import EwasteResponse   # or whatever class you need
from .data_loader import DataLoader
from .vector_store import VectorStore

class RAGEngine:
    def __init__(self):
        print("🚀 Initializing RAG Engine...")
        self.data_loader = DataLoader()
        self.vector_store = VectorStore()
        self.df = None
        self._initialize()
        
    def _initialize(self):
        """Initialize all components"""
        # Load dataset
        print("📊 Loading dataset...")
        self.df = self.data_loader.load_dataset()
        
        # Setup vector store with regulations
        print("🔍 Setting up vector store...")
        self._setup_vector_store()
        print("✅ RAG Engine ready!")
        
    def _setup_vector_store(self):
        """Setup vector store with regulatory documents"""
        # Create documents from dataset
        documents = []
        
        for _, row in self.df.iterrows():
            doc = f"""
            Device: {row.get('Device_Type', 'Unknown')}
            Category: {row.get('Device_Category', 'Unknown')}
            Hazard: {row.get('Hazard_Level', 'Medium')}
            Materials: {row.get('Material_Composition', 'Various')}
            Disposal: {row.get('Disposal_Method', 'Authorized Recycling')}
            Regulations: {row.get('Regulatory_Reference', 'E-Waste Rules 2022')}
            """
            documents.append(doc.strip())
        
        # Add to vector store
        self.vector_store.add_documents(documents)
        
    def analyze_query(self, query: str) -> Dict:
        """Analyze user query"""
        query_lower = query.lower()
        
        # Detect device type from dataset
        detected_device = None
        for device in self.df['Device_Type'].unique():
            if str(device).lower() in query_lower:
                detected_device = device
                break
        
        # Detect intent
        intents = {
            'disposal': ['dispose', 'throw', 'discard', 'dump', 'get rid'],
            'recycle': ['recycle', 'reuse', 'refurbish'],
            'hazard': ['hazard', 'danger', 'toxic', 'harmful', 'safe'],
            'regulation': ['regulation', 'rule', 'law', 'legal', 'compliance']
        }
        
        intent = 'general'
        for key, keywords in intents.items():
            if any(k in query_lower for k in keywords):
                intent = key
                break
        
        return {
            'device_type': detected_device or 'electronic device',
            'intent': intent,
            'query': query
        }
    
    def retrieve_information(self, analysis: Dict) -> Dict:
        """Retrieve information from dataset and vector store"""
        device = analysis['device_type']
        
        # Search in dataset
        devices = self.data_loader.get_device_by_type(device)
        
        if len(devices) > 0:
            device_data = devices.iloc[0]
            
            hazard_info = {
                'level': device_data.get('Hazard_Level', 'Medium'),
                'category': device_data.get('Hazard_Category', 'Electronic Waste'),
                'materials': str(device_data.get('Material_Composition', 'Lead;Lithium')).split(';')[:3]
            }
            
            disposal_info = {
                'method': device_data.get('Disposal_Method', 'Authorized Recycling'),
                'collection': device_data.get('Collection_Scheme', 'E-waste Center'),
                'recycling_status': device_data.get('Recycling_Status', 'Yes')
            }
            
            regulatory_info = {
                'laws': [device_data.get('Applicable_Law', 'E-Waste Rules 2022')],
                'epr': device_data.get('EPR_Required', 'Yes'),
                'reference': device_data.get('Regulatory_Reference', 'CPCB Guidelines')
            }
            
            environmental_info = {
                'carbon': device_data.get('Carbon_Footprint_kg', 'N/A'),
                'score': device_data.get('Environmental_Impact_Score', 'N/A'),
                'chemicals': str(device_data.get('Chemicals_Released', 'Lead;Mercury')).split(';')
            }
        else:
            # Default values
            hazard_info = {
                'level': 'Medium',
                'category': 'Electronic Waste',
                'materials': ['Lead', 'Lithium', 'Mercury']
            }
            disposal_info = {
                'method': 'Authorized E-Waste Recycling',
                'collection': 'CPCB Authorized Center',
                'recycling_status': 'Yes'
            }
            regulatory_info = {
                'laws': ['E-Waste (Management) Rules 2022'],
                'epr': 'Yes',
                'reference': 'CPCB Guidelines'
            }
            environmental_info = {
                'carbon': 250,
                'score': 50,
                'chemicals': ['Lead', 'Brominated flame retardants']
            }
        
        # Search vector store
        vector_results = self.vector_store.search(analysis['query'], k=3)
        
        return {
            'hazard': hazard_info,
            'disposal': disposal_info,
            'regulatory': regulatory_info,
            'environmental': environmental_info,
            'vector_results': vector_results
        }
    
    def generate_recommendation(self, analysis: Dict, info: Dict) -> Dict:
        """Generate recommendations"""
        device = analysis['device_type'].lower()
        hazard = info['hazard']
        
        # Device-specific recommendations
        if 'battery' in device:
            disposal = "⚠️ CRITICAL: Take to authorized battery recycling facility. Tape terminals before transport. Do not dispose in regular trash."
            recycling = "Lithium-ion batteries require specialized recycling. Never incinerate or landfill."
        elif 'laptop' in device or 'computer' in device:
            disposal = f"{info['disposal']['method']}. ⚠️ IMPORTANT: Backup data and perform factory reset. Remove battery if possible."
            recycling = "Valuable metals can be recovered. Check manufacturer take-back programs."
        elif 'phone' in device or 'mobile' in device:
            disposal = f"{info['disposal']['method']}. Remove SIM card and perform factory reset before disposal."
            recycling = "Can be refurbished or recycled. Valuable materials can be extracted."
        elif 'printer' in device:
            disposal = f"{info['disposal']['method']}. Return empty cartridges to manufacturer for recycling."
            recycling = "Cartridges can be refilled. Plastic housing is recyclable."
        else:
            disposal = info['disposal']['method']
            recycling = f"Take to authorized e-waste recycler. Contains {', '.join(hazard['materials'])}"
        
        return {
            'disposal_method': disposal,
            'recycling_recommendation': recycling
        }
    
    def process_query(self, query: str) -> EwasteResponse:
        """Main processing pipeline"""
        # Step 1: Analyze query
        analysis = self.analyze_query(query)
        
        # Step 2: Retrieve information
        info = self.retrieve_information(analysis)
        
        # Step 3: Generate recommendation
        recommendation = self.generate_recommendation(analysis, info)
        
        # Step 4: Extract regulations from vector results
        regulations = []
        for res in info['vector_results'][:3]:
            regulations.append(res['document'][:200])
        
        # Step 5: Add regulatory info
        for law in info['regulatory']['laws']:
            regulations.append(law)
        
        # Step 6: Create response
        response = EwasteResponse(
            device_type=analysis['device_type'],
            hazard_level=info['hazard']['level'],
            hazard_materials=info['hazard']['materials'],
            disposal_method=recommendation['disposal_method'],
            recycling_recommendation=recommendation['recycling_recommendation'],
            regulations=list(set(regulations))[:5],
            confidence_score=0.85 if analysis['device_type'] != 'electronic device' else 0.70
        )
        
        return response
    
    def get_analytics(self) -> Dict:
        """Get analytics data"""
        return self.data_loader.get_stats()