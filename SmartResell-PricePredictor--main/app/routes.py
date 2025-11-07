"""
Routes for the smartphone price predictor application.
"""
from flask import Blueprint, render_template, request
import json
from app.utils import (
    load_model_data,
    initialize_brand_data,
    make_sample_from_user,
    round_price_last_two_digits
)

bp = Blueprint('main', __name__)

# Load model data once when module is imported
model_data = load_model_data()
lr_model = model_data['model']
scaler = model_data['scaler']
df_processed = model_data.get('processed_data')

# Initialize brand data
brand_models, brand_defaults = initialize_brand_data(df_processed)


@bp.route('/', methods=['GET', 'POST'])
def home():
    """Main route for the price estimator form."""
    prediction = None
    message = None
    last_estimate = None
    brands = sorted(brand_models.keys())
    brand_models_json = json.dumps(brand_models)

    if request.method == 'POST':
        brand = request.form.get('brand_name')
        model = request.form.get('model')
        try:
            ram_capacity = float(request.form.get('ram_capacity', 4))
            internal_memory = float(request.form.get('internal_memory', 64))
            # used_time is submitted in months (1-60). Convert to years for depreciation calculations.
            used_months = int(request.form.get('used_time', 1))
            if used_months < 1 or used_months > 60:
                raise ValueError('used_time out of allowed range')
            used_time = float(used_months) / 12.0
        except ValueError:
            message = 'Invalid numeric input. Ensure used time is between 1 and 60 months.'
            return render_template('index.html', brands=brands, brand_models_json=brand_models_json, 
                                 prediction=prediction, message=message)

        # If brand not present, do not predict
        if brand not in brand_models:
            message = 'Brand not found in dataset — cannot predict.'
            return render_template('index.html', brands=brands, brand_models_json=brand_models_json, 
                                 prediction=prediction, message=message)

        # Battery health is only used for Apple devices. For other brands default to 100%.
        try:
            if brand and brand.lower() == 'apple':
                battery_health = float(request.form.get('battery_health', 100))
            else:
                battery_health = 100.0
        except ValueError:
            message = 'Invalid battery health input.'
            return render_template('index.html', brands=brands, brand_models_json=brand_models_json, 
                                 prediction=prediction, message=message)

        sample, err = make_sample_from_user(brand, model, ram_capacity, internal_memory, 
                                          df_processed, brand_defaults, brand_models)
        if err == 'unknown_brand':
            message = 'Brand not found in dataset — cannot predict.'
            return render_template('index.html', brands=brands, brand_models_json=brand_models_json, 
                                 prediction=prediction, message=message)

        # Scale and predict
        sample_scaled = scaler.transform(sample)
        pred = lr_model.predict(sample_scaled)[0]

        # Apply simple depreciation based on used_time and battery_health
        # Assumptions: 10% value loss per year of use, battery health scales value linearly under 100%
        depreciation_rate_per_year = 0.10
        age_factor = max(0.0, 1.0 - depreciation_rate_per_year * used_time)
        battery_factor = max(0.0, battery_health / 100.0)

        adjusted = pred * age_factor * battery_factor

        # Round last two digits as requested (rule: last2>=50 round up else down)
        rounded = round_price_last_two_digits(adjusted)

        # Label currency as NPR. If you want conversion, change conversion_rate below.
        conversion_rate = 1.0  # multiply predicted value by this to convert to NPR if needed
        final_price_npr = int(round(rounded * conversion_rate))

        prediction = final_price_npr

        # Prepare a small summary of the estimate to show on the page
        last_estimate = {
            'price_npr': final_price_npr,
            'brand': brand,
            'model': model or '',
            'ram_capacity': int(ram_capacity),
            'internal_memory': int(internal_memory),
            'used_time': used_time,
            'used_months': int(used_months),
            'battery_health': int(battery_health)
        }

    return render_template('index.html', brands=brands, brand_models_json=brand_models_json, 
                         prediction=prediction, message=message, last_estimate=last_estimate)

