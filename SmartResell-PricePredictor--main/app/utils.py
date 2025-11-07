"""
Utility functions for the smartphone price predictor application.
"""
import pandas as pd
import os


def load_model_data():
    """Load the saved model and processed dataframe from the data directory."""
    import pickle
    
    # Get the project root directory (parent of app directory)
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    model_path = os.path.join(project_root, 'data', 'smartphone_price_predictor.pkl')
    
    with open(model_path, 'rb') as f:
        model_data = pickle.load(f)
    
    return model_data


def initialize_brand_data(df_processed):
    """
    Build brand -> models mapping and brand-level defaults to fill missing features.
    
    Args:
        df_processed: Processed dataframe from the model
        
    Returns:
        tuple: (brand_models dict, brand_defaults dict)
    """
    brand_models = {}
    brand_defaults = {}
    
    for brand in sorted(df_processed['brand_name'].unique()):
        models = sorted(df_processed[df_processed['brand_name'] == brand]['model'].dropna().unique().tolist())
        brand_models[brand] = models
        subset = df_processed[df_processed['brand_name'] == brand]
        
        # compute simple defaults (mode for categorical, median for numeric)
        defaults = {}
        defaults['os'] = subset['os'].mode().iloc[0] if not subset['os'].mode().empty else df_processed['os'].mode().iloc[0]
        defaults['processor_brand'] = subset['processor_brand'].mode().iloc[0] if not subset['processor_brand'].mode().empty else df_processed['processor_brand'].mode().iloc[0]
        
        for numcol in ['screen_size', 'battery_capacity', 'processor_speed', 'refresh_rate', 'num_rear_cameras', 'num_front_cameras']:
            defaults[numcol] = subset[numcol].median() if numcol in subset.columns else df_processed[numcol].median()
        
        for boolcol in ['has_5g', 'has_nfc', 'has_ir_blaster']:
            defaults[boolcol] = int(subset[boolcol].mode().iloc[0]) if not subset[boolcol].mode().empty else int(df_processed[boolcol].mode().iloc[0])
        
        brand_defaults[brand] = defaults
    
    return brand_models, brand_defaults


def make_sample_from_user(brand, model, ram_gb, storage_gb, df_processed, brand_defaults, brand_models):
    """
    Create a feature vector for the model using the user's minimal inputs plus brand-level defaults.
    
    Args:
        brand: Brand name
        model: Model name (optional)
        ram_gb: RAM capacity in GB
        storage_gb: Storage capacity in GB
        df_processed: Processed dataframe
        brand_defaults: Dictionary of brand defaults
        brand_models: Dictionary of brand models
        
    Returns:
        tuple: (sample DataFrame, error message or None)
    """
    if brand not in brand_models:
        return None, "unknown_brand"

    defaults = brand_defaults[brand]

    # encode categorical indices consistent with processed dataframe unique lists
    brand_index = df_processed['brand_name'].unique().tolist().index(brand)
    os_index = df_processed['os'].unique().tolist().index(defaults['os'])
    proc_index = df_processed['processor_brand'].unique().tolist().index(defaults['processor_brand'])

    sample = pd.DataFrame({
        'brand_name_encoded': [brand_index],
        'os_encoded': [os_index],
        'processor_brand_encoded': [proc_index],
        'ram_capacity': [float(ram_gb)],
        'internal_memory': [float(storage_gb)],
        'screen_size': [float(defaults['screen_size'])],
        'battery_capacity': [float(defaults['battery_capacity'])],
        'num_rear_cameras': [float(defaults['num_rear_cameras'])],
        'num_front_cameras': [float(defaults['num_front_cameras'])],
        'processor_speed': [float(defaults['processor_speed'])],
        'has_5g': [int(defaults['has_5g'])],
        'has_nfc': [int(defaults['has_nfc'])],
        'has_ir_blaster': [int(defaults['has_ir_blaster'])],
        'refresh_rate': [float(defaults['refresh_rate'])]
    })

    return sample, None


def round_price_last_two_digits(price):
    """
    Round price by looking at last two digits: if >=50 round up to next 100, else round down.
    
    Args:
        price: Price to round
        
    Returns:
        int: Rounded price
    """
    try:
        p = int(round(price))
    except Exception:
        return price
    last2 = p % 100
    if last2 >= 50:
        p = p + (100 - last2)
    else:
        p = p - last2
    return p

