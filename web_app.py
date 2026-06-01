from flask import Flask, render_template, request, send_file, redirect, url_for, flash
import os
from werkzeug.utils import secure_filename
import threading
import time

# Import QC functions from imd_tool
from imd_tool import run_aws_qc, run_arg_qc

UPLOAD_DIR = os.path.join(os.getcwd(), 'uploads')
os.makedirs(UPLOAD_DIR, exist_ok=True)
OUTPUT_DIR = UPLOAD_DIR

app = Flask(__name__)
app.secret_key = 'imd-web-secret'

ALLOWED_EXT = {'csv'}

def allowed(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXT

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate():
    # Files: tn_aws, pdy_aws, tn_arg, pdy_arg
    files = {}
    for key in ('tn_aws', 'pdy_aws', 'tn_arg', 'pdy_arg'):
        f = request.files.get(key)
        if f and f.filename and allowed(f.filename):
            fname = secure_filename(f.filename)
            path = os.path.join(UPLOAD_DIR, f"{key}_" + fname)
            f.save(path)
            files[key] = path

    mode = request.form.get('mode')
    results = []

    try:
        if 'tn_aws' in files:
            pdy = files.get('pdy_aws')
            out = run_aws_qc(files['tn_aws'], pdy)
            results.append(out)
        if 'tn_arg' in files:
            pdy = files.get('pdy_arg')
            out = run_arg_qc(files['tn_arg'], pdy)
            results.append(out)
    except Exception as e:
        flash(f'Error during processing: {e}', 'danger')
        return redirect(url_for('index'))

    if results:
        # If single result, send it; otherwise create a simple zip
        if len(results) == 1:
            return send_file(results[0], as_attachment=True)
        else:
            # create zip
            import zipfile
            zip_path = os.path.join(OUTPUT_DIR, 'imd_reports.zip')
            with zipfile.ZipFile(zip_path, 'w') as zf:
                for p in results:
                    zf.write(p, os.path.basename(p))
            return send_file(zip_path, as_attachment=True)
    flash('No CSV files uploaded.', 'warning')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
