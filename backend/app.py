"""
Flask API Server for Twitter Wrapped
Provides endpoints for processing Twitter archive data
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import tempfile
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge
import traceback

from data_parser import TwitterArchiveParser
from metrics_calculator import MetricsCalculator
from network_analyzer import NetworkAnalyzer
from content_analyzer import ContentAnalyzer
from timing_analyzer import TimingAnalyzer
from personality_assigner import PersonalityAssigner

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend

# Configuration
# Allow larger archives (up to ~4GB)
app.config['MAX_CONTENT_LENGTH'] = 4 * 1024 * 1024 * 1024  # 4GB
# Use custom temp directory with more space
app.config['UPLOAD_FOLDER'] = r'D:\upload_tmp'

ALLOWED_EXTENSIONS = {'zip'}


def allowed_file(filename: str) -> bool:
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.errorhandler(RequestEntityTooLarge)
def handle_file_too_large(e):
    """Return JSON error when uploaded file exceeds MAX_CONTENT_LENGTH"""
    return jsonify({
        'error': 'Dosya çok büyük',
        'details': 'ZIP boyutu sunucu limitini aşıyor'
    }), 413


def _safe_cleanup(parser: TwitterArchiveParser, temp_path: str) -> None:
    """Best-effort cleanup of extracted data and uploaded zip"""
    try:
        if parser is not None:
            parser.cleanup()
    except Exception:
        traceback.print_exc()

    if temp_path and os.path.exists(temp_path):
        try:
            os.remove(temp_path)
        except Exception:
            traceback.print_exc()


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'message': 'Twitter Wrapped API is running'})


@app.route('/api/analyze', methods=['POST'])
def analyze_twitter_archive():
    """
    Main endpoint to analyze Twitter archive
    Expects: ZIP file upload
    Returns: Complete analysis results
    """
    parser = None
    temp_path = None
    try:
        # Check if file was uploaded
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400

        file = request.files['file']

        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Please upload a ZIP file'}), 400

        # Get target year (default: 2025)
        target_year = request.form.get('year', 2025, type=int)

        # Save uploaded file temporarily
        filename = secure_filename(file.filename)
        temp_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(temp_path)

        try:
            # Parse data
            parser = TwitterArchiveParser(temp_path, target_year)
            parser.extract_archive()

            tweets_df = parser.parse_tweets()
            likes_df = parser.parse_likes()
            followers_df, following_df = parser.parse_followers()
            block_count, mute_count = parser.parse_blocks_mutes()

            # Check if we have any data
            if len(tweets_df) == 0:
                _safe_cleanup(parser, temp_path)
                return jsonify({
                    'error': f'{target_year} yilina ait tweet bulunamadi. Lutfen farkli bir yil deneyin.'
                }), 400

            # Calculate metrics
            metrics_calc = MetricsCalculator(tweets_df)
            metrics = metrics_calc.get_all_metrics()

            # Network analysis
            network_analyzer = NetworkAnalyzer(tweets_df)
            network = network_analyzer.get_all_network_metrics(block_count, mute_count)

            # Content analysis
            content_analyzer = ContentAnalyzer(tweets_df)
            content = content_analyzer.get_all_content_metrics()

            # Timing analysis
            timing_analyzer = TimingAnalyzer(tweets_df)
            timing = timing_analyzer.get_all_timing_metrics()

            # Combine all metrics for personality assignment
            all_metrics = {
                'metrics': metrics,
                'network': network,
                'content': content,
                'timing': timing
            }

            # Assign personality
            personality_assigner = PersonalityAssigner()
            personality = personality_assigner.assign_personality(all_metrics)

            # Build final response
            response = {
                'success': True,
                'year': target_year,
                'metrics': metrics,
                'network': network,
                'content': content,
                'timing': timing,
                'personality': personality,
                'summary': {
                    'total_tweets': metrics['total_tweets'],
                    'total_engagement': metrics['engagement']['total_engagement'],
                    'personality_type': personality['name']
                }
            }

            # Cleanup
            _safe_cleanup(parser, temp_path)

            return jsonify(response)

        except FileNotFoundError as e:
            _safe_cleanup(parser, temp_path)
            traceback.print_exc()
            return jsonify({
                'error': "Twitter arivi formati taninamadi. Lutfen Twitter'dan indirdiginiz orijinal ZIP dosyasini yukleyin.",
                'details': str(e)
            }), 400
        except Exception as e:
            _safe_cleanup(parser, temp_path)
            traceback.print_exc()
            return jsonify({
                'error': 'Analiz sirasinda bir hata olustu',
                'details': str(e)
            }), 400

    except Exception as e:
        _safe_cleanup(parser, temp_path)
        traceback.print_exc()
        return jsonify({
            'error': 'Analiz sirasinda bir hata olustu',
            'details': str(e)
        }), 500


if __name__ == '__main__':
    print(">> Twitter Wrapped API baslatiliyor...")
    print(">> API: http://localhost:5000")
    print(">> Health check: http://localhost:5000/api/health")
    print(">> Upload endpoint: http://localhost:5000/api/analyze")
    app.run(debug=True, host='0.0.0.0', port=5000)
