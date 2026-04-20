import pandas as pd
import os

class DataLoader:
    def __init__(self, data_path=None):
        if data_path is None:
            # Get the directory of this file
            current_dir = os.path.dirname(os.path.abspath(__file__))
            data_path = os.path.join(current_dir, '..', 'data', 'ewaste_dataset_final.csv')
        self.data_path = data_path
        self.df = None
        
    def load_dataset(self):
        """Load and prepare the e-waste dataset"""
        try:
            self.df = pd.read_csv(self.data_path)
            print(f"✅ Loaded {len(self.df)} records from dataset")
            print(f"📊 Columns: {list(self.df.columns)[:10]}...")
            
            # Data cleaning
            self.df = self.df.fillna('Unknown')
            
            # Create hazard numeric for sorting
            self.df['Hazard_Numeric'] = self.df['Hazard_Level'].map({
                'Low': 1, 
                'Medium': 2, 
                'High': 3,
                'Critical': 4
            }).fillna(2)
            
            return self.df
        except Exception as e:
            print(f"❌ Error loading dataset: {e}")
            print("Creating sample dataset...")
            self._create_sample_data()
            return self.df
    
    def _create_sample_data(self):
        """Create sample data if CSV not found"""
        sample_data = {
            'Device_ID': ['DEV001', 'DEV002', 'DEV003'],
            'Device_Category': ['IT Equipment', 'Telecom Device', 'Peripherals'],
            'Device_Type': ['Laptop', 'Mobile Phone', 'Printer'],
            'Brand': ['Dell', 'Samsung', 'HP'],
            'Hazard_Level': ['High', 'Medium', 'Low'],
            'Hazard_Category': ['Category I', 'Category II', 'Category III'],
            'Material_Composition': ['Lithium;Lead', 'Lithium;Copper', 'Plastic;Metal'],
            'Disposal_Method': ['Authorized Recycling', 'Retailer Exchange', 'Recycling Center'],
            'Collection_Scheme': ['Producer Take-Back', 'Retailer Exchange', 'Municipal Drive'],
            'Regulatory_Reference': ['E-Waste Rules 2022', 'CPCB Guidelines', 'EPR Requirements'],
            'Applicable_Law': ['E-Waste Management Rules 2022', 'Hazardous Waste Rules', 'EPR Rules'],
            'EPR_Required': ['Yes', 'No', 'Yes'],
            'Carbon_Footprint_kg': [443.09, 310.39, 404.95],
            'Environmental_Impact_Score': [83, 100, 72],
            'Recycling_Status': ['Yes', 'Yes', 'Partial'],
            'Reuse_Potential': ['Medium', 'Medium', 'Low'],
            'Economic_Value_INR': [3658.67, 2677.07, 1540.17],
            'Toxicity_Level': ['Low', 'Low', 'High'],
            'Chemicals_Released': ['Furans;Electrolytes', 'Brominated flame retardants', 'Lead fumes;Furans']
        }
        self.df = pd.DataFrame(sample_data)
        print(f"✅ Created sample dataset with {len(self.df)} records")
    
    def get_device_by_type(self, device_type):
        """Get devices matching type"""
        if self.df is None:
            self.load_dataset()
        devices = self.df[self.df['Device_Type'].str.contains(device_type, case=False, na=False)]
        return devices
    
    def search_devices(self, query):
        """Search devices by query"""
        if self.df is None:
            self.load_dataset()
        
        # Search in multiple columns
        mask = pd.Series(False, index=self.df.index)
        search_cols = ['Device_Type', 'Device_Category', 'Brand', 'Material_Composition']
        
        for col in search_cols:
            if col in self.df.columns:
                mask |= self.df[col].astype(str).str.contains(query, case=False, na=False)
        
        return self.df[mask]
    
    def get_stats(self):
        """Get dataset statistics"""
        if self.df is None:
            self.load_dataset()
        
        return {
            'total_devices': len(self.df),
            'categories': self.df['Device_Category'].value_counts().to_dict(),
            'hazard_distribution': self.df['Hazard_Level'].value_counts().to_dict(),
            'brands': self.df['Brand'].value_counts().head(10).to_dict(),
            'avg_carbon': self.df['Carbon_Footprint_kg'].mean(),
            'recycling_rate': (self.df['Recycling_Status'] == 'Yes').mean() * 100
        }