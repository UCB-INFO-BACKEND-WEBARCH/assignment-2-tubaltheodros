import os
import logging
from app import create_app

# Setup logging
logging.basicConfig(level=logging.INFO)

app = create_app()

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
