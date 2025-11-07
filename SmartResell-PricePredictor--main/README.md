# SmartResell Price Estimator

This Flask application provides a simple UI to estimate secondhand smartphone prices using a trained Linear Regression model.

## What the app does

- Uses only brands and models from the dataset. If a brand is not in the dataset the app will not predict.
- Form fields: Brand (select from dataset), Model (populated after selecting brand), RAM (GB), Internal memory (GB), Used time (months), Battery health (%).
- The server fills missing technical fields using brand-level defaults computed from the dataset, runs the Linear Regression model, then applies a simple depreciation:
  - 10% value loss per year of use (configurable in `app/routes.py`)
  - Battery health scales linearly (e.g., 80% battery health multiplies predicted price by 0.80)
- Final price is rounded by inspecting the last two digits: if last two digits >= 50 it rounds up to the next 100, otherwise it rounds down to the nearest 100.
- The shown currency is labelled as NPR. If you need a conversion from the model's original currency, set `conversion_rate` in `app/routes.py`.

## Folder structure

```
Project/
├── app/
│   ├── __init__.py          # Flask app factory
│   ├── routes.py            # Application routes
│   ├── utils.py             # Helper functions
│   ├── static/              # Static files (CSS, JS, images)
│   │   ├── css/
│   │   ├── js/
│   │   └── images/
│   └── templates/
│       └── index.html        # Main UI template
├── data/
│   ├── smartphone_price_predictor.pkl  # Saved model + scaler + processed data
│   └── Smartphones_cleaned_dataset.csv  # Dataset
├── notebooks/
│   └── datamodel.ipynb      # Notebook used to build and save model
├── run.py                   # Application entry point
├── requirements.txt         # Python dependencies
├── README.md               # This file
└── .gitignore              # Git ignore rules
```

## How to run

### Prerequisites

- Python 3.7 or higher
- Virtual environment (recommended)

### Setup

1. Create a virtual environment (recommended):

```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Make sure `smartphone_price_predictor.pkl` is present in the `data/` directory.

### Running the application

Run the Flask app:

```bash
python run.py
```

Or using Flask directly:

```bash
flask run
```

The application will start on `http://127.0.0.1:5001` (or the port specified by the `PORT` environment variable).

Open your browser and navigate to the URL shown in the terminal.

## Notes and assumptions

- If a brand is not found in the dataset the app will not predict and will show a warning.
- The rounding rule and depreciation percentages are reasonable defaults. If you'd like different rules (for example, percentage per year or rounding to nearest 1000), update `app/routes.py`.
- Conversion to NPR is not applied automatically — set `conversion_rate` in `app/routes.py` if the original model outputs a different currency and you want conversion.

## Development

The application uses Flask's application factory pattern for better organization and testability. The main components are:

- `app/__init__.py`: Creates and configures the Flask application
- `app/routes.py`: Defines all application routes
- `app/utils.py`: Contains utility functions for model loading and data processing
- `run.py`: Entry point for running the application

## Next steps you might want

- Retrain the model using `model` as a feature (actual model name) so model selection influences predictions.
- Add client-side validation and prettier UI.
- Replace the simple depreciation logic with a model-based or market-driven adjustment.
- Add unit tests for the application.
