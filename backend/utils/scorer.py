import pandas as pd
import numpy as np

def score_data(input_csv, output_csv):
    """Score data based on nom, secteur, and location, and output selected columns."""
    # Read input CSV
    df = pd.read_csv(input_csv)
    df = df.replace('NaN', np.nan)
    
    # Define European countries for location bonus
    european_countries = ['fr', 'de', 'it', 'es', 'nl', 'be', 'at', 'ch', 'dk', 'fi', 'se', 'no', 'ie', 'pt', 'pl']
    
    def calculate_score(row):
        """Calculate score based on presence of nom, secteur, and location."""
        name_not_nan = pd.notna(row['nom'])
        sector_not_nan = pd.notna(row['secteur'])
        location_not_nan = pd.notna(row['location'])
        
        if name_not_nan and sector_not_nan and location_not_nan:
            base_score = 100
            if row['location'] in european_countries:
                base_score += 10
            return base_score
        elif name_not_nan and sector_not_nan and not location_not_nan:
            return 75
        elif name_not_nan and location_not_nan and not sector_not_nan:
            base_score = 50
            if row['location'] in european_countries:
                base_score += 10
            return base_score
        elif name_not_nan and not sector_not_nan and not location_not_nan:
            return 25
        else:
            return 0
    
    # Apply scoring
    df['score'] = df.apply(calculate_score, axis=1)
    
    # Select only the desired columns
    output_columns = ['link', 'email', 'secteur', 'nom', 'location', 'score']
    df = df[output_columns]
    
    # Save to output CSV
    df.to_csv(output_csv, index=False)