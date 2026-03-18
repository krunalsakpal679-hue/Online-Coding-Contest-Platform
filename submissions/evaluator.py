# submissions/evaluator.py
import subprocess
import tempfile
import os
import time
from .models import Submission

def evaluate_submission(submission_id):
    # WARNING: Never run user-submitted code out in the open root environment in production!
    # This implies using Docker, cgroups, or firecracker microVMs on an isolated worker pool.
    try:
        submission = Submission.objects.get(id=submission_id)
        problem = submission.problem
        
        language = submission.language
        code = submission.code
        time_limit = problem.time_limit or 2.0
        
        config = {
            'python3': {
                'extension': '.py',
                'compile': None,
                'command': ['python', '{src}']
            },
            'cpp': {
                'extension': '.cpp',
                'compile': ['g++', '-o', '{out}', '{src}', '-std=c++17'],
                'command': ['{out}']
            },
            'java': {
                'extension': '.java',
                'compile': ['javac', '{src}'],
                'command': ['java', '-cp', '{dir}', 'Main']
            },
            'javascript': {
                'extension': '.js',
                'compile': None,
                'command': ['node', '{src}']
            }
        }
        
        if language not in config:
            submission.verdict = 'RE'
            submission.error_output = f"Language '{language}' unsupported."
            submission.save()
            return
            
        cfg = config[language]
        
        with tempfile.TemporaryDirectory() as temp_dir:
            file_name = 'Main' if language == 'java' else 'source'
            src_path = os.path.join(temp_dir, f"{file_name}{cfg['extension']}")
            out_path = os.path.join(temp_dir, "prog.out" if os.name != 'nt' else "prog.exe")
            
            with open(src_path, 'w', encoding='utf-8') as f:
                f.write(code)
                
            # Compile
            if cfg['compile']:
                compile_cmd = [part.format(src=src_path, out=out_path, dir=temp_dir) for part in cfg['compile']]
                try:
                    c_res = subprocess.run(compile_cmd, capture_output=True, text=True, timeout=10)
                    if c_res.returncode != 0:
                        submission.verdict = 'CE'
                        submission.error_output = c_res.stderr
                        submission.save()
                        return
                except subprocess.TimeoutExpired:
                    submission.verdict = 'CE'
                    submission.error_output = "Compilation Time Limit Exceeded"
                    submission.save()
                    return
                except Exception as e:
                    submission.verdict = 'CE'
                    submission.error_output = f"Compiler Error: {str(e)}"
                    submission.save()
                    return
                    
            # Run
            run_cmd = [part.format(src=src_path, out=out_path, dir=temp_dir) for part in cfg['command']]
            sample_in = problem.sample_input or ""
            expected_out = (problem.sample_output or "").strip()
            
            start_time = time.time()
            try:
                r_res = subprocess.run(
                    run_cmd,
                    input=sample_in,
                    capture_output=True,
                    text=True,
                    timeout=time_limit
                )
                
                time_taken = time.time() - start_time
                submission.time_used = time_taken
                
                if r_res.returncode != 0:
                    submission.verdict = 'RE'
                    submission.error_output = r_res.stderr or "Runtime Error (No stderr output)"
                else:
                    stdout_str = r_res.stdout.strip()
                    # Normalize expected outputs exactly the same as stdout
                    stdout_str = stdout_str.replace('\r\n', '\n')
                    expected_str = expected_out.replace('\r\n', '\n')
                    
                    if stdout_str == expected_str:
                        submission.verdict = 'AC'
                    else:
                        submission.verdict = 'WA'
                        
            except subprocess.TimeoutExpired:
                submission.verdict = 'TLE'
                submission.time_used = time_limit
            except Exception as e:
                submission.verdict = 'RE'
                submission.error_output = f"Execution Engine Error: {str(e)}"
                
            submission.memory_used = 0  # Placeholder, robust tracking requires psutil
            submission.save()
            
            try:
                from leaderboard.utils import update_leaderboard, update_global_rankings
                update_leaderboard(submission)
                update_global_rankings(submission)
            except ImportError:
                pass
                
    except Exception as e:
        try:
            sub = Submission.objects.get(id=submission_id)
            sub.verdict = 'RE'
            sub.error_output = f"System Error: {str(e)}"
            sub.save()
        except:
            pass
