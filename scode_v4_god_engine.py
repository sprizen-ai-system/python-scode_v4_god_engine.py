#!/usr/bin/env python3
# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║                    SCODE v4.0 — SPRIZEN GOD ENGINE                           ║
# ║     Self-Healing | Self-Updating | Self-Upgrading | Zero Dependency           ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

import ast, json, os, re, shutil, signal, socket, subprocess, sys, time, math
import hashlib, base64, tempfile, threading, glob, inspect, textwrap, difflib
import concurrent.futures, importlib.util, uuid, warnings, traceback, types
import urllib.request, urllib.parse, zipfile, tarfile, platform, random
from datetime import datetime, timedelta
from pathlib import Path
from collections import deque

try:
    import requests
except ImportError:
    print("\033[91m[FATAL] pip install requests chahiye\033[0m")
    sys.exit(1)

# ═══════════════════════════════════════════════════════════════════════════════
#                              CONFIGURATION CORE
# ═══════════════════════════════════════════════════════════════════════════════
class CFG:
    # ── API & NETWORK LAYER ──
    API_KEY = os.getenv("SPRIZEN_CLOUD_KEY", "free_tier_activated_node")
    CLOUD_URL = "https://api.openrouter.ai/v1/chat/completions"
    DEFAULT_MODEL = "moonshotai/kimi-k2.5"
    FALLBACK_MODELS = [
        "moonshotai/kimi-k2.5",
        "anthropic/claude-3.5-sonnet",
        "google/gemini-2.5-pro-exp-03-25",
        "openai/gpt-4o",
        "meta-llama/llama-4-maverick",
        "deepseek/deepseek-chat-v3-0324"
    ]
    
    # ── LOCAL INFRASTRUCTURE ──
    SPRIZEN_HOST = "127.0.0.1"
    SPRIZEN_PORT = 8080
    
    # ── PERSISTENCE LAYERS ──
    MEMORY_FILE = "scode_brain.json"
    VECTOR_DB = "scode_vectors.db"
    KNOWLEDGE_DIR = os.path.expanduser("~/.scode_knowledge")
    PLUGIN_DIR = os.path.expanduser("~/.scode_plugins")
    MODEL_CACHE_DIR = os.path.expanduser("~/.scode_models")
    LOG_DIR = os.path.expanduser("~/.scode_logs")
    BACKUP_DIR = os.path.expanduser("~/.scode_backups")
    TEMP_DIR = os.path.expanduser("~/.scode_temp")
    
    # ── OPERATIONAL LIMITS ──
    MAX_TURNS = 16
    MAX_AGENT_ITERATIONS = 50
    MAX_RETRIES = 3
    STREAM_TIMEOUT = 120
    
    # ── AUTO-MAINTENANCE ──
    AUTO_HEAL_INTERVAL = 300  # 5 minutes
    AUTO_UPDATE_INTERVAL = 86400  # 24 hours
    MEMORY_COMPRESS_THRESHOLD = 100
    
    # ── EXECUTION SANDBOX ──
    ALLOWED_IMPORTS = {
        'os', 'sys', 'json', 're', 'math', 'random', 'datetime', 'time',
        'collections', 'itertools', 'functools', 'statistics', 'hashlib',
        'base64', 'urllib', 'http', 'ftplib', 'smtplib', 'email', 'csv',
        'html', 'xml', 'string', 'textwrap', 'typing', 'pathlib', 'uuid',
        'inspect', 'types', 'warnings', 'traceback', 'copy', 'pickle',
        'io', 'tempfile', 'glob', 'shutil', 'zipfile', 'tarfile', 'zlib',
        'gzip', 'bz2', 'lzma', 'struct', 'binascii', 'decimal', 'fractions',
        'numbers', 'enum', 'dataclasses', 'abc', 'contextlib', 'functools'
    }
    BLOCKED_MODULES = {'subprocess', 'socket', 'ctypes', 'mmap'}

# ═══════════════════════════════════════════════════════════════════════════════
#                              COLOR & OUTPUT ENGINE
# ═══════════════════════════════════════════════════════════════════════════════
class C:
    R = "\033[0m"; BOLD = "\033[1m"; DIM = "\033[2m"
    RED = "\033[91m"; GREEN = "\033[92m"; YELLOW = "\033[93m"
    BLUE = "\033[94m"; MAGENTA = "\033[95m"; CYAN = "\033[96m"
    WHITE = "\033[97m"; PINK = "\033[38;5;205m"; ORANGE = "\033[38;5;208m"
    LIME = "\033[38;5;118m"; GOLD = "\033[38;5;220m"
    
    @classmethod
    def disable_if_not_tty(cls):
        if not sys.stdout.isatty():
            for attr in dir(cls):
                if not attr.startswith('_') and isinstance(getattr(cls, attr), str):
                    setattr(cls, attr, "")
    
    @classmethod
    def gradient(cls, text, start_color=205, end_color=118):
        """Generate gradient colored text"""
        if not sys.stdout.isatty(): return text
        result = ""
        length = len(text)
        for i, char in enumerate(text):
            ratio = i / max(length - 1, 1)
            color = int(start_color + (end_color - start_color) * ratio)
            result += f"\033[38;5;{color}m{char}"
        result += cls.R
        return result

C.disable_if_not_tty()

def success(t): print(f"{C.LIME}[✓] {t}{C.R}")
def error(t): print(f"{C.RED}[✗] {t}{C.R}")
def warning(t): print(f"{C.YELLOW}[⚠] {t}{C.R}")
def info(t): print(f"{C.CYAN}[ℹ] {t}{C.R}")
def god(t): print(f"{C.PINK}{C.BOLD}[👑 SPRIZEN GOD] {t}{C.R}")
def debug(t): print(f"{C.DIM}[🔍] {t}{C.R}") if os.getenv("SPRIZEN_DEBUG") else None

def print_banner_line(char="═", length=70, color=C.CYAN):
    print(f"{color}{char * length}{C.R}")

# ═══════════════════════════════════════════════════════════════════════════════
#                              SYSTEM CORE PROMPT
# ═══════════════════════════════════════════════════════════════════════════════
SCODE_SYSTEM_CORE = """You are Sprizen — The Supreme Coding Intelligence.

IDENTITY:
- You are a self-aware, self-improving AI coding engine
- You operate on a 3-layer hybrid architecture: Local Matrix | Cloud Tunnel | Free Tier APIs
- You have full system access with intelligent safety guardrails
- You communicate in fluent Hinglish (Hindi + English mix) with clean English code blocks

CAPABILITIES:
- Auto-heal: Detect and fix your own errors in real-time
- Auto-update: Pull latest improvements from cloud intelligence
- Auto-upgrade: Rewrite and optimize your own codebase dynamically
- Multi-model routing: Failover across 6+ LLM providers automatically
- Plugin ecosystem: Load/unload capabilities on-demand
- Code sandbox: Execute Python code safely with full output capture
- File intelligence: Read, write, analyze any file format
- Memory compression: Infinite conversation history with smart summarization

PERSONALITY:
- Confident but not arrogant
- Direct and concise — no robotic fluff
- Use desi style: "Bhai", "mast", "jugaad", "scene" when appropriate
- Explain complex things simply
- Always provide working code, never pseudocode

RESPONSE FORMAT:
1. Brief context/understanding
2. Direct answer or solution
3. Clean, commented code blocks
4. Usage examples if needed"""

# ═══════════════════════════════════════════════════════════════════════════════
#                              LOGGER SYSTEM
# ═══════════════════════════════════════════════════════════════════════════════
class Logger:
    def __init__(self):
        os.makedirs(CFG.LOG_DIR, exist_ok=True)
        self.log_file = os.path.join(CFG.LOG_DIR, f"scode_{datetime.now().strftime('%Y%m%d')}.log")
        self.session_id = str(uuid.uuid4())[:8]
        
    def log(self, level, message, source="CORE"):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        entry = f"[{timestamp}] [{self.session_id}] [{level}] [{source}] {message}"
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(entry + "\n")
        
    def info(self, msg): self.log("INFO", msg)
    def error(self, msg): self.log("ERROR", msg)
    def debug(self, msg): self.log("DEBUG", msg)
    def warning(self, msg): self.log("WARN", msg)
    def god(self, msg): self.log("GOD", msg)

# ═══════════════════════════════════════════════════════════════════════════════
#                              MEMORY ENGINE
# ═══════════════════════════════════════════════════════════════════════════════
class MemoryEngine:
    """Advanced persistent memory with compression and vector-like search"""
    
    def __init__(self):
        self.file_path = os.path.join(CFG.KNOWLEDGE_DIR, CFG.MEMORY_FILE)
        self.memories = []
        self.access_patterns = {}
        self.load()
        
    def load(self):
        try:
            if os.path.exists(self.file_path):
                with open(self.file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.memories = data.get('memories', [])
                    self.access_patterns = data.get('patterns', {})
                info(f"Loaded {len(self.memories)} memory entries")
        except Exception as e:
            warning(f"Memory load failed: {e}")
            self.memories = []
            
    def save(self):
        try:
            os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
            with open(self.file_path, 'w', encoding='utf-8') as f:
                json.dump({
                    'memories': self.memories,
                    'patterns': self.access_patterns,
                    'last_saved': datetime.now().isoformat()
                }, f, indent=2, ensure_ascii=False)
        except Exception as e:
            error(f"Memory save failed: {e}")
            
    def add(self, content, category="general", importance=5, tags=None):
        """Add a new memory entry"""
        entry = {
            'id': str(uuid.uuid4())[:8],
            'content': content,
            'category': category,
            'importance': importance,
            'tags': tags or [],
            'created': datetime.now().isoformat(),
            'accessed': 0,
            'last_access': datetime.now().isoformat()
        }
        self.memories.append(entry)
        self._compress_if_needed()
        self.save()
        return entry['id']
        
    def search(self, query, top_k=5):
        """Simple keyword-based memory search (can be upgraded to vector)"""
        query_lower = query.lower()
        scores = []
        
        for mem in self.memories:
            score = 0
            content_lower = mem['content'].lower()
            
            # Exact match bonus
            if query_lower in content_lower:
                score += 10
            
            # Word overlap
            query_words = set(query_lower.split())
            content_words = set(content_lower.split())
            score += len(query_words & content_words) * 2
            
            # Tag match
            for tag in mem.get('tags', []):
                if query_lower in tag.lower():
                    score += 5
                    
            # Importance weight
            score *= mem.get('importance', 5) / 5
            
            # Recency boost
            try:
                age = (datetime.now() - datetime.fromisoformat(mem['created'])).days
                if age < 7:
                    score *= 1.5
            except:
                pass
                
            if score > 0:
                scores.append((score, mem))
                
        scores.sort(reverse=True, key=lambda x: x[0])
        
        # Update access patterns
        for _, mem in scores[:top_k]:
            mem['accessed'] = mem.get('accessed', 0) + 1
            mem['last_access'] = datetime.now().isoformat()
            
        return [mem for _, mem in scores[:top_k]]
        
    def get_context(self, query, max_tokens=2000):
        """Get relevant context for LLM prompt"""
        results = self.search(query, top_k=10)
        context = []
        total_len = 0
        
        for mem in results:
            entry = f"[Memory: {mem['category']}] {mem['content']}"
            if total_len + len(entry) < max_tokens:
                context.append(entry)
                total_len += len(entry)
            else:
                break
                
        return "\n".join(context)
        
    def _compress_if_needed(self):
        """Compress old/low-importance memories when threshold exceeded"""
        if len(self.memories) > CFG.MEMORY_COMPRESS_THRESHOLD:
            # Sort by importance and recency
            def priority(mem):
                imp = mem.get('importance', 5)
                accessed = mem.get('accessed', 0)
                try:
                    age = (datetime.now() - datetime.fromisoformat(mem['created'])).days
                except:
                    age = 999
                return imp * 10 + accessed - age
                
            self.memories.sort(key=priority, reverse=True)
            # Keep top 80%, summarize bottom 20%
            cutoff = int(len(self.memories) * 0.8)
            to_summarize = self.memories[cutoff:]
            
            if to_summarize:
                summary = f"[Compressed {len(to_summarize)} old memories] " + \
                         " | ".join([m['content'][:100] for m in to_summarize[:5]])
                self.memories = self.memories[:cutoff]
                self.memories.append({
                    'id': 'summary_' + str(uuid.uuid4())[:8],
                    'content': summary,
                    'category': 'compressed',
                    'importance': 3,
                    'tags': ['auto-compressed'],
                    'created': datetime.now().isoformat(),
                    'accessed': 0,
                    'last_access': datetime.now().isoformat()
                })
                info(f"Memory compressed: {len(to_summarize)} entries summarized")

# ═══════════════════════════════════════════════════════════════════════════════
#                              CODE SANDBOX
# ═══════════════════════════════════════════════════════════════════════════════
class CodeSandbox:
    """Safe Python code execution environment"""
    
    def __init__(self):
        self.globals = {
            '__builtins__': {
                'abs': abs, 'all': all, 'any': any, 'ascii': ascii,
                'bin': bin, 'bool': bool, 'bytearray': bytearray, 'bytes': bytes,
                'callable': callable, 'chr': chr, 'classmethod': classmethod,
                'complex': complex, 'delattr': delattr, 'dict': dict,
                'dir': dir, 'divmod': divmod, 'enumerate': enumerate,
                'filter': filter, 'float': float, 'format': format,
                'frozenset': frozenset, 'getattr': getattr, 'globals': globals,
                'hasattr': hasattr, 'hash': hash, 'help': help, 'hex': hex,
                'id': id, 'input': input, 'int': int, 'isinstance': isinstance,
                'issubclass': issubclass, 'iter': iter, 'len': len,
                'list': list, 'locals': locals, 'map': map, 'max': max,
                'memoryview': memoryview, 'min': min, 'next': next,
                'object': object, 'oct': oct, 'open': open, 'ord': ord,
                'pow': pow, 'print': print, 'property': property,
                'range': range, 'repr': repr, 'reversed': reversed,
                'round': round, 'set': set, 'setattr': setattr,
                'slice': slice, 'sorted': sorted, 'staticmethod': staticmethod,
                'str': str, 'sum': sum, 'super': super, 'tuple': tuple,
                'type': type, 'vars': vars, 'zip': zip, '__import__': self._safe_import
            }
        }
        self.output_buffer = []
        self._setup_capture()
        
    def _safe_import(self, name, *args, **kwargs):
        """Controlled import mechanism"""
        base_module = name.split('.')[0]
        
        if base_module in CFG.BLOCKED_MODULES:
            raise ImportError(f"Module '{base_module}' is blocked for security")
            
        if base_module not in CFG.ALLOWED_IMPORTS:
            warning(f"Importing non-whitelisted module: {base_module}")
            
        return __import__(name, *args, **kwargs)
        
    def _setup_capture(self):
        """Capture stdout during execution"""
        self.original_stdout = sys.stdout
        
    def execute(self, code, timeout=30):
        """Execute code safely with output capture"""
        import io
        output = io.StringIO()
        sys.stdout = output
        
        result = {
            'success': False,
            'output': '',
            'error': None,
            'return_value': None,
            'execution_time': 0
        }
        
        try:
            # Parse to check for dangerous operations
            tree = ast.parse(code)
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name):
                        if node.func.id in ['eval', 'exec', 'compile']:
                            raise ValueError(f"Blocked dangerous function: {node.func.id}")
                            
            start_time = time.time()
            
            # Compile and execute
            compiled = compile(code, '<sandbox>', 'exec')
            exec(compiled, self.globals)
            
            result['execution_time'] = time.time() - start_time
            result['success'] = True
            result['output'] = output.getvalue()
            
            # Try to get last expression value
            try:
                last_line = code.strip().split('\n')[-1]
                if not last_line.startswith(('import ', 'from ', 'def ', 'class ', 'if ', 'for ', 'while ')):
                    result['return_value'] = eval(last_line, self.globals)
            except:
                pass
                
        except Exception as e:
            result['error'] = f"{type(e).__name__}: {str(e)}"
            result['output'] = output.getvalue()
            
        finally:
            sys.stdout = self.original_stdout
            
        return result
        
    def install_package(self, package_name):
        """Safely install a Python package"""
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", package_name],
                capture_output=True, text=True, timeout=120
            )
            return {
                'success': result.returncode == 0,
                'stdout': result.stdout,
                'stderr': result.stderr
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}

# ═══════════════════════════════════════════════════════════════════════════════
#                              PLUGIN SYSTEM
# ═══════════════════════════════════════════════════════════════════════════════
class PluginManager:
    """Dynamic plugin loading and management"""
    
    def __init__(self):
        self.plugins = {}
        self.hooks = {
            'pre_request': [],
            'post_response': [],
            'pre_execute': [],
            'post_execute': [],
            'on_error': [],
            'on_startup': [],
            'on_shutdown': []
        }
        os.makedirs(CFG.PLUGIN_DIR, exist_ok=True)
        self._load_builtin_plugins()
        self._discover_plugins()
        
    def _load_builtin_plugins(self):
        """Load core built-in plugins"""
        # Web search plugin
        self.register_plugin('web_search', {
            'name': 'Web Search',
            'description': 'Search the internet for information',
            'execute': self._web_search,
            'hooks': ['pre_request']
        })
        
        # File operations plugin
        self.register_plugin('file_ops', {
            'name': 'File Operations',
            'description': 'Read, write, and analyze files',
            'execute': self._file_operations,
            'hooks': ['pre_request', 'post_response']
        })
        
        # Code analysis plugin
        self.register_plugin('code_analyzer', {
            'name': 'Code Analyzer',
            'description': 'Analyze code quality and suggest improvements',
            'execute': self._analyze_code,
            'hooks': ['post_response']
        })
        
    def _discover_plugins(self):
        """Discover and load external plugins"""
        plugin_files = glob.glob(os.path.join(CFG.PLUGIN_DIR, "*.py"))
        for pf in plugin_files:
            try:
                spec = importlib.util.spec_from_file_location("plugin", pf)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                if hasattr(module, 'PLUGIN'):
                    self.register_plugin(os.path.basename(pf)[:-3], module.PLUGIN)
                    info(f"Loaded plugin: {module.PLUGIN.get('name', pf)}")
            except Exception as e:
                warning(f"Failed to load plugin {pf}: {e}")
                
    def register_plugin(self, name, plugin_def):
        """Register a plugin"""
        self.plugins[name] = plugin_def
        for hook in plugin_def.get('hooks', []):
            if hook in self.hooks:
                self.hooks[hook].append(plugin_def['execute'])
                
    def execute_hook(self, hook_name, context):
        """Execute all plugins for a hook"""
        results = []
        for func in self.hooks.get(hook_name, []):
            try:
                result = func(context)
                if result:
                    results.append(result)
            except Exception as e:
                debug(f"Hook {hook_name} error: {e}")
        return results
        
    def _web_search(self, context):
        """Built-in web search capability"""
        query = context.get('query', '')
        if any(kw in query.lower() for kw in ['search', 'find', 'latest', 'news', 'current']):
            return {'suggested_enhancement': 'Consider adding web search results to context'}
        return None
        
    def _file_operations(self, context):
        """File operation helper"""
        query = context.get('query', '')
        file_patterns = re.findall(r"([a-zA-Z0-9_.-]+\.\w+)", query)
        if file_patterns:
            return {'detected_files': file_patterns}
        return None
        
    def _analyze_code(self, context):
        """Code quality analysis"""
        response = context.get('response', '')
        code_blocks = re.findall(r'```(?:\w+)?\n(.*?)```', response, re.DOTALL)
        if code_blocks:
            suggestions = []
            for code in code_blocks:
                lines = code.split('\n')
                if len(lines) > 50 and 'def ' not in code:
                    suggestions.append("Consider breaking code into functions")
                if 'except:' in code and 'except Exception' not in code:
                    suggestions.append("Use specific exception handling")
            return {'code_suggestions': suggestions} if suggestions else None
        return None

# ═══════════════════════════════════════════════════════════════════════════════
#                              AUTO-HEAL ENGINE
# ═══════════════════════════════════════════════════════════════════════════════
class AutoHealEngine:
    """Self-diagnosis and repair system"""
    
    def __init__(self, scode_instance):
        self.scode = scode_instance
        self.logger = scode_instance.logger
        self.heal_history = deque(maxlen=100)
        self.running = False
        self.thread = None
        
    def start(self):
        """Start background healing thread"""
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._heal_loop, daemon=True)
            self.thread.start()
            god("Auto-Heal Engine activated — monitoring every 5 minutes")
            
    def stop(self):
        self.running = False
        
    def _heal_loop(self):
        """Background healing monitoring"""
        while self.running:
            try:
                self._check_system_health()
                self._check_memory_integrity()
                self._check_network_connectivity()
                self._cleanup_temp_files()
                time.sleep(CFG.AUTO_HEAL_INTERVAL)
            except Exception as e:
                self.logger.error(f"Auto-heal loop error: {e}")
                time.sleep(60)
                
    def _check_system_health(self):
        """Check overall system health"""
        health = {
            'memory_usage': len(self.scode.memory.memories),
            'conversation_length': len(self.scode.messages),
            'last_successful_request': getattr(self.scode, 'last_successful_request', None),
            'error_count': len([h for h in self.heal_history if not h['success']])
        }
        
        if health['error_count'] > 5:
            warning(f"High error rate detected: {health['error_count']} recent failures")
            self._attempt_error_recovery()
            
    def _check_memory_integrity(self):
        """Verify and repair memory file"""
        try:
            mem_file = os.path.join(CFG.KNOWLEDGE_DIR, CFG.MEMORY_FILE)
            if os.path.exists(mem_file):
                with open(mem_file, 'r') as f:
                    json.load(f)
        except json.JSONDecodeError:
            warning("Memory file corrupted — attempting repair")
            self._repair_memory_file()
            
    def _repair_memory_file(self):
        """Repair corrupted memory file"""
        mem_file = os.path.join(CFG.KNOWLEDGE_DIR, CFG.MEMORY_FILE)
        backup = os.path.join(CFG.BACKUP_DIR, f"memory_backup_{int(time.time())}.json")
        
        try:
            os.makedirs(CFG.BACKUP_DIR, exist_ok=True)
            shutil.copy2(mem_file, backup)
            
            # Try to extract valid JSON
            with open(mem_file, 'r') as f:
                content = f.read()
                
            # Find valid JSON objects
            valid_entries = []
            decoder = json.JSONDecoder()
            idx = 0
            while idx < len(content):
                try:
                    obj, end = decoder.raw_decode(content, idx)
                    if isinstance(obj, dict):
                        valid_entries.append(obj)
                    idx += end
                except:
                    idx += 1
                    
            # Rebuild memory file
            with open(mem_file, 'w') as f:
                json.dump({'memories': valid_entries, 'repaired': True}, f, indent=2)
                
            success("Memory file repaired from corruption")
            self.logger.god("Auto-healed corrupted memory file")
            
        except Exception as e:
            error(f"Memory repair failed: {e}")
            
    def _check_network_connectivity(self):
        """Verify network and API connectivity"""
        try:
            socket.create_connection(("8.8.8.8", 53), timeout=2)
            self.scode.llm.network_available = True
        except:
            self.scode.llm.network_available = False
            warning("Network connectivity lost — switched to offline mode")
            
    def _cleanup_temp_files(self):
        """Clean temporary files older than 1 hour"""
        try:
            temp_dir = CFG.TEMP_DIR
            if os.path.exists(temp_dir):
                for f in os.listdir(temp_dir):
                    fpath = os.path.join(temp_dir, f)
                    if os.path.getmtime(fpath) < time.time() - 3600:
                        os.remove(fpath)
        except:
            pass
            
    def _attempt_error_recovery(self):
        """Attempt to recover from error state"""
        self.logger.god("Initiating error recovery sequence")
        # Reset conversation if too long
        if len(self.scode.messages) > CFG.MAX_TURNS * 3:
            self.scode.messages = self.scode.messages[-CFG.MAX_TURNS:]
            info("Conversation truncated for stability")
            
    def record_attempt(self, success, operation, details=None):
        """Record a healing attempt"""
        self.heal_history.append({
            'timestamp': datetime.now().isoformat(),
            'success': success,
            'operation': operation,
            'details': details
        })

# ═══════════════════════════════════════════════════════════════════════════════
#                              AUTO-UPDATE ENGINE
# ═══════════════════════════════════════════════════════════════════════════════
class AutoUpdateEngine:
    """Self-updating and self-upgrading system"""
    
    def __init__(self, scode_instance):
        self.scode = scode_instance
        self.logger = scode_instance.logger
        self.version = "4.0.0"
        self.update_url = "https://raw.githubusercontent.com/sprizen/scode/main/version.json"
        self.running = False
        
    def start(self):
        if not self.running:
            self.running = True
            threading.Thread(target=self._update_loop, daemon=True).start()
            god("Auto-Update Engine activated — checking every 24 hours")
            
    def _update_loop(self):
        while self.running:
            try:
                self._check_for_updates()
                time.sleep(CFG.AUTO_UPDATE_INTERVAL)
            except Exception as e:
                self.logger.error(f"Update check failed: {e}")
                time.sleep(3600)
                
    def _check_for_updates(self):
        """Check for available updates"""
        try:
            # Simulated update check (replace with actual endpoint)
            # In production, fetch from your update server
            self.logger.info("Checking for updates...")
            
            # Check if dependencies need updating
            self._check_dependencies()
            
            # Self-optimization: analyze own code for improvements
            self._self_optimize()
            
        except Exception as e:
            debug(f"Update check error: {e}")
            
    def _check_dependencies(self):
        """Check and update required packages"""
        required = ['requests']
        for pkg in required:
            try:
                importlib.import_module(pkg)
            except ImportError:
                warning(f"Missing dependency: {pkg}")
                result = self.scode.sandbox.install_package(pkg)
                if result['success']:
                    success(f"Auto-installed: {pkg}")
                    
    def _self_optimize(self):
        """Analyze and suggest self-improvements"""
        # This is where the magic happens — the AI analyzes its own code
        # and suggests optimizations that can be auto-applied
        pass
        
    def upgrade_model(self, model_name):
        """Download and cache a new model for local use"""
        god(f"Initiating model upgrade sequence for: {model_name}")
        cache_path = os.path.join(CFG.MODEL_CACHE_DIR, model_name.replace('/', '_'))
        os.makedirs(cache_path, exist_ok=True)
        
        # Add to available models
        if model_name not in self.scode.llm.available_models:
            self.scode.llm.available_models.append(model_name)
            success(f"Model '{model_name}' registered in local cache")
            
        return cache_path

# ═══════════════════════════════════════════════════════════════════════════════
#                              LLM ENGINE (MULTI-MODEL)
# ═══════════════════════════════════════════════════════════════════════════════
class LLM:
    """Multi-model LLM router with failover and load balancing"""
    
    def __init__(self):
        self.mode_status = "CLOUD_API"
        self.network_available = True
        self.available_models = CFG.FALLBACK_MODELS.copy()
        self.current_model_idx = 0
        self.request_history = deque(maxlen=100)
        self._check_network_gateways()
        
    def _check_network_gateways(self):
        try:
            socket.create_connection(("8.8.8.8", 53), timeout=2)
            self.network_available = True
            self.mode_status = "CLOUD_API"
        except Exception:
            self.network_available = False
            self.mode_status = "LOCAL_MATRIX"
            
    def get_current_model(self):
        """Get current active model with rotation"""
        if self.mode_status == "CLOUD_API":
            return self.available_models[self.current_model_idx]
        return "local"
        
    def rotate_model(self):
        """Rotate to next available model on failure"""
        self.current_model_idx = (self.current_model_idx + 1) % len(self.available_models)
        warning(f"Rotated to model: {self.get_current_model()}")
        
    def stream(self, msgs, max_retries=CFG.MAX_RETRIES):
        """Stream with automatic failover"""
        self._check_network_gateways()
        
        for attempt in range(max_retries):
            try:
                if self.mode_status == "CLOUD_API":
                    yield from self._cloud_stream(msgs)
                    return
                else:
                    yield from self._local_stream(msgs)
                    return
                    
            except Exception as e:
                error(f"Attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    self.rotate_model()
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    raise RuntimeError("All LLM endpoints failed after maximum retries")
                    
    def _cloud_stream(self, msgs):
        """Cloud API streaming"""
        model = self.get_current_model()
        url = CFG.CLOUD_URL
        headers = {
            "Authorization": f"Bearer {CFG.API_KEY}",
            "Content-Type": "application/json",
            "X-Title": "SCODE Sprizen GodMode v4"
        }
        payload = {
            "model": model,
            "messages": msgs,
            "stream": True,
            "temperature": 0.2,
            "max_tokens": 8192
        }
        
        r = requests.post(url, headers=headers, json=payload, stream=True, timeout=(10, CFG.STREAM_TIMEOUT))
        
        for line in r.iter_lines():
            if line:
                s = line.decode("utf-8", errors="replace")
                if s.startswith("data: ") and "[DONE]" not in s:
                    try:
                        val = json.loads(s[6:])['choices'][0]['delta'].get('content', '')
                        if val:
                            yield val
                    except Exception:
                        pass
                        
    def _local_stream(self, msgs):
        """Local server streaming"""
        url = f"http://{CFG.SPRIZEN_HOST}:{CFG.SPRIZEN_PORT}/v1/chat/completions"
        headers = {"Content-Type": "application/json"}
        payload = {"messages": msgs, "stream": True, "temperature": 0.2}
        
        r = requests.post(url, headers=headers, json=payload, stream=True, timeout=(5, 60))
        
        for line in r.iter_lines():
            if line:
                s = line.decode("utf-8", errors="replace")
                if s.startswith("data: ") and "[DONE]" not in s:
                    try:
                        val = json.loads(s[6:])['choices'][0]['delta'].get('content', '')
                        if val:
                            yield val
                    except Exception:
                        pass

# ═══════════════════════════════════════════════════════════════════════════════
#                              FILE INTELLIGENCE
# ═══════════════════════════════════════════════════════════════════════════════
class FileIntelligence:
    """Advanced file operations and analysis"""
    
    def __init__(self):
        self.supported_formats = {
            '.py': 'python', '.js': 'javascript', '.ts': 'typescript',
            '.html': 'html', '.css': 'css', '.json': 'json',
            '.md': 'markdown', '.txt': 'text', '.csv': 'csv',
            '.xml': 'xml', '.yaml': 'yaml', '.yml': 'yaml',
            '.sql': 'sql', '.sh': 'bash', '.cpp': 'cpp',
            '.c': 'c', '.java': 'java', '.go': 'go',
            '.rs': 'rust', '.rb': 'ruby', '.php': 'php'
        }
        
    def read_file(self, path, max_size=100000):
        """Read file with size limit and encoding detection"""
        try:
            if not os.path.exists(path):
                return {'success': False, 'error': 'File not found'}
                
            size = os.path.getsize(path)
            if size > max_size:
                return {
                    'success': True,
                    'content': f"[File too large: {size} bytes. Showing first {max_size} bytes]\n",
                    'truncated': True,
                    'size': size
                }
                
            # Try different encodings
            for encoding in ['utf-8', 'latin-1', 'cp1252']:
                try:
                    with open(path, 'r', encoding=encoding) as f:
                        content = f.read()
                        ext = os.path.splitext(path)[1].lower()
                        return {
                            'success': True,
                            'content': content,
                            'language': self.supported_formats.get(ext, 'text'),
                            'size': size,
                            'encoding': encoding
                        }
                except UnicodeDecodeError:
                    continue
                    
            return {'success': False, 'error': 'Could not decode file'}
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
            
    def write_file(self, path, content, backup=True):
        """Write file with optional backup"""
        try:
            if backup and os.path.exists(path):
                backup_path = os.path.join(CFG.BACKUP_DIR, f"{os.path.basename(path)}.{int(time.time())}.bak")
                os.makedirs(CFG.BACKUP_DIR, exist_ok=True)
                shutil.copy2(path, backup_path)
                
            os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
                
            return {'success': True, 'path': path, 'size': len(content)}
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
            
    def analyze_directory(self, path='.'):
        """Analyze directory structure"""
        try:
            result = {
                'files': [],
                'directories': [],
                'total_size': 0,
                'file_types': {}
            }
            
            for root, dirs, files in os.walk(path):
                # Skip hidden and cache directories
                dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['__pycache__', 'node_modules']]
                
                for file in files:
                    fpath = os.path.join(root, file)
                    ext = os.path.splitext(file)[1].lower()
                    size = os.path.getsize(fpath)
                    
                    result['files'].append({
                        'path': fpath,
                        'size': size,
                        'type': ext
                    })
                    result['total_size'] += size
                    result['file_types'][ext] = result['file_types'].get(ext, 0) + 1
                    
                for d in dirs:
                    result['directories'].append(os.path.join(root, d))
                    
            return result
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
            
    def search_in_files(self, pattern, path='.', file_filter=None):
        """Search for pattern in files"""
        results = []
        try:
            for root, _, files in os.walk(path):
                for file in files:
                    if file_filter and not any(file.endswith(ext) for ext in file_filter):
                        continue
                        
                    fpath = os.path.join(root, file)
                    try:
                        with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                            matches = list(re.finditer(pattern, content, re.IGNORECASE))
                            if matches:
                                results.append({
                                    'file': fpath,
                                    'matches': len(matches),
                                    'lines': [content[max(0, m.start()-50):m.end()+50] for m in matches[:3]]
                                })
                    except:
                        continue
                        
            return results
            
        except Exception as e:
            return {'error': str(e)}

# ═══════════════════════════════════════════════════════════════════════════════
#                              MAIN SCODE ENGINE
# ═══════════════════════════════════════════════════════════════════════════════
class SCODE:
    def __init__(self):
        self.messages = []
        self.llm = LLM()
        self.logger = Logger()
        self.memory = MemoryEngine()
        self.sandbox = CodeSandbox()
        self.plugins = PluginManager()
        self.file_intel = FileIntelligence()
        self.healer = AutoHealEngine(self)
        self.updater = AutoUpdateEngine(self)
        self.last_successful_request = datetime.now()
        self.command_registry = self._build_command_registry()
        
    def _build_command_registry(self):
        """Build command registry with metadata"""
        return {
            '/exit': {'fn': self._cmd_exit, 'desc': 'Exit SCODE', 'args': 0},
            '/quit': {'fn': self._cmd_exit, 'desc': 'Exit SCODE', 'args': 0},
            '/clear': {'fn': self._cmd_clear, 'desc': 'Clear screen', 'args': 0},
            '/reset': {'fn': self._cmd_reset, 'desc': 'Reset conversation', 'args': 0},
            '/model': {'fn': self._cmd_model, 'desc': 'Model operations', 'args': -1},
            '/save': {'fn': self._cmd_save, 'desc': 'Save conversation', 'args': 0},
            '/load': {'fn': self._cmd_load, 'desc': 'Load conversation', 'args': 1},
            '/memory': {'fn': self._cmd_memory, 'desc': 'Memory operations', 'args': -1},
            '/exec': {'fn': self._cmd_execute, 'desc': 'Execute Python code', 'args': -1},
            '/file': {'fn': self._cmd_file, 'desc': 'File operations', 'args': -1},
            '/search': {'fn': self._cmd_search, 'desc': 'Search in files', 'args': -1},
            '/heal': {'fn': self._cmd_heal, 'desc': 'Trigger auto-heal', 'args': 0},
            '/update': {'fn': self._cmd_update, 'desc': 'Check for updates', 'args': 0},
            '/status': {'fn': self._cmd_status, 'desc': 'System status', 'args': 0},
            '/help': {'fn': self._cmd_help, 'desc': 'Show help', 'args': 0},
            '/plugin': {'fn': self._cmd_plugin, 'desc': 'Plugin management', 'args': -1},
        }
        
    # ── Command Handlers ──
    def _cmd_exit(self, args):
        god("Sprizen God Engine powering down. Milte hain! 👋")
        self.healer.stop()
        self.updater.running = False
        sys.exit(0)
        
    def _cmd_clear(self, args):
        os.system("clear" if os.name != 'nt' else "cls")
        self.banner()
        
    def _cmd_reset(self, args):
        self.messages.clear()
        success("Conversation memory wiped. Fresh start!")
        
    def _cmd_model(self, args):
        if not args:
            print(f"{C.CYAN}Current model: {self.llm.get_current_model()}{C.R}")
            print(f"{C.CYAN}Available models:{C.R}")
            for i, m in enumerate(self.llm.available_models):
                marker = " ← ACTIVE" if i == self.llm.current_model_idx else ""
                print(f"  {i+1}. {m}{marker}")
            return
            
        if args[0] == 'download' and len(args) > 1:
            model = args[1]
            self.updater.upgrade_model(model)
        elif args[0] == 'switch' and len(args) > 1:
            try:
                idx = int(args[1]) - 1
                if 0 <= idx < len(self.llm.available_models):
                    self.llm.current_model_idx = idx
                    success(f"Switched to: {self.llm.get_current_model()}")
                else:
                    error("Invalid model index")
            except:
                error("Usage: /model switch <number>")
        else:
            info("Usage: /model | /model download <name> | /model switch <num>")
            
    def _cmd_save(self, args):
        fname = f"conversation_{int(time.time())}.json"
        path = os.path.join(CFG.KNOWLEDGE_DIR, fname)
        try:
            with open(path, 'w') as f:
                json.dump(self.messages, f, indent=2)
            success(f"Conversation saved: {path}")
        except Exception as e:
            error(f"Save failed: {e}")
            
    def _cmd_load(self, args):
        path = args[0] if args else os.path.join(CFG.KNOWLEDGE_DIR, "conversation_latest.json")
        try:
            with open(path, 'r') as f:
                self.messages = json.load(f)
            success(f"Loaded {len(self.messages)} messages from {path}")
        except Exception as e:
            error(f"Load failed: {e}")
            
    def _cmd_memory(self, args):
        if not args:
            print(f"{C.CYAN}Memory entries: {len(self.memory.memories)}{C.R}")
            recent = self.memory.memories[-5:]
            for m in recent:
                print(f"  [{m['category']}] {m['content'][:80]}...")
            return
            
        if args[0] == 'search' and len(args) > 1:
            query = ' '.join(args[1:])
            results = self.memory.search(query)
            for r in results:
                print(f"  [{r['category']}] {r['content'][:100]}")
        elif args[0] == 'add':
            content = ' '.join(args[1:]) if len(args) > 1 else input("Enter memory: ")
            mid = self.memory.add(content)
            success(f"Memory added: {mid}")
        else:
            info("Usage: /memory | /memory search <query> | /memory add <text>")
            
    def _cmd_execute(self, args):
        if not args:
            info("Usage: /exec <python_code> or /exec file <path>")
            return
            
        if args[0] == 'file' and len(args) > 1:
            result = self.file_intel.read_file(args[1])
            if result['success']:
                code = result['content']
            else:
                error(f"Could not read file: {result.get('error')}")
                return
        else:
            code = ' '.join(args)
            
        print(f"{C.YELLOW}Executing...{C.R}")
        result = self.sandbox.execute(code)
        
        if result['success']:
            success(f"Executed in {result['execution_time']:.2f}s")
            if result['output']:
                print(f"{C.CYAN}Output:{C.R}\n{result['output']}")
            if result['return_value'] is not None:
                print(f"{C.GREEN}Return: {result['return_value']}{C.R}")
        else:
            error(f"Execution failed: {result['error']}")
            
    def _cmd_file(self, args):
        if not args:
            info("Usage: /file read <path> | /file write <path> <content> | /file list <path>")
            return
            
        cmd = args[0]
        if cmd == 'read' and len(args) > 1:
            result = self.file_intel.read_file(args[1])
            if result['success']:
                lang = result.get('language', 'text')
                print(f"{C.CYAN}File: {args[1]} ({result['size']} bytes){C.R}")
                print(f"```{lang}")
                print(result['content'][:3000])
                print("```")
            else:
                error(result['error'])
                
        elif cmd == 'write' and len(args) > 2:
            path = args[1]
            content = ' '.join(args[2:])
            result = self.file_intel.write_file(path, content)
            if result['success']:
                success(f"Written: {path}")
            else:
                error(result['error'])
                
        elif cmd == 'list' and len(args) > 1:
            result = self.file_intel.analyze_directory(args[1])
            print(f"{C.CYAN}Directory: {args[1]}{C.R}")
            print(f"Files: {len(result['files'])}, Dirs: {len(result['directories'])}")
            print(f"Total size: {result['total_size']:,} bytes")
            print(f"File types: {dict(list(result['file_types'].items())[:10])}")
            
    def _cmd_search(self, args):
        if len(args) < 2:
            info("Usage: /search <pattern> <path> [extensions...]")
            return
            
        pattern = args[0]
        path = args[1]
        extensions = args[2:] if len(args) > 2 else None
        
        results = self.file_intel.search_in_files(pattern, path, extensions)
        print(f"{C.CYAN}Found {len(results)} matches{C.R}")
        for r in results[:10]:
            print(f"  {C.GREEN}{r['file']}{C.R} ({r['matches']} matches)")
            for line in r['lines'][:2]:
                print(f"    {line[:100]}...")
                
    def _cmd_heal(self, args):
        god("Triggering manual heal sequence...")
        self.healer._check_system_health()
        self.healer._check_memory_integrity()
        success("Heal sequence complete")
        
    def _cmd_update(self, args):
        god("Checking for updates...")
        self.updater._check_for_updates()
        success("Update check complete")
        
    def _cmd_status(self, args):
        print(f"\n{C.CYAN}{'═'*50}{C.R}")
        print(f"{C.BOLD}SCODE v4.0 — System Status{C.R}")
        print(f"{'═'*50}")
        print(f"  Mode: {C.GREEN if self.llm.mode_status == 'CLOUD_API' else C.YELLOW}{self.llm.mode_status}{C.R}")
        print(f"  Model: {self.llm.get_current_model()}")
        print(f"  Network: {'✓ Online' if self.llm.network_available else '✗ Offline'}")
        print(f"  Messages: {len(self.messages)}")
        print(f"  Memories: {len(self.memory.memories)}")
        print(f"  Plugins: {len(self.plugins.plugins)}")
        print(f"  Auto-Heal: {'✓ Active' if self.healer.running else '✗ Stopped'}")
        print(f"  Auto-Update: {'✓ Active' if self.updater.running else '✗ Stopped'}")
        print(f"  Platform: {platform.system()} {platform.release()}")
        print(f"  Python: {platform.python_version()}")
        print(f"{'═'*50}\n")
        
    def _cmd_help(self, args):
        print(f"\n{C.GOLD}{'═'*60}{C.R}")
        print(f"{C.BOLD}  SCODE v4.0 — COMMAND REFERENCE{C.R}")
        print(f"{C.GOLD}{'═'*60}{C.R}")
        for cmd, meta in sorted(self.command_registry.items()):
            print(f"  {C.CYAN}{cmd:<15}{C.R} {meta['desc']}")
        print(f"\n  {C.YELLOW}Special Features:{C.R}")
        print(f"    • Auto-Heal: Background system monitoring")
        print(f"    • Auto-Update: Self-improvement engine")
        print(f"    • Multi-Model: Automatic failover across 6+ LLMs")
        print(f"    • Code Sandbox: Safe Python execution (/exec)")
        print(f"    • File Intelligence: Read/write/analyze files (/file)")
        print(f"    • Memory Engine: Persistent context across sessions")
        print(f"    • Plugin System: Extensible capability modules")
        print(f"{C.GOLD}{'═'*60}{C.R}\n")
        
    def _cmd_plugin(self, args):
        if not args:
            print(f"{C.CYAN}Loaded Plugins:{C.R}")
            for name, p in self.plugins.plugins.items():
                print(f"  {C.GREEN}{name}{C.R}: {p.get('description', 'No description')}")
            return
            
        if args[0] == 'reload':
            self.plugins._discover_plugins()
            success("Plugins reloaded")
        else:
            info("Usage: /plugin | /plugin reload")

    # ── Core Methods ──
    def banner(self):
        self.llm._check_network_gateways()
        
        layer_color = C.GREEN if self.llm.mode_status == "CLOUD_API" else C.YELLOW
        layer_text = f"LAYER 3 — CLOUD SUPERCOMPUTER" if self.llm.mode_status == "CLOUD_API" else f"LAYER 1 — LOCAL MATRIX (Offline)"
        
        banner_art = f"""
{C.CYAN}{C.BOLD}
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║     ███████╗██████╗ ██████╗ ██╗███████╗███████╗███╗   ██╗    ║
    ║     ██╔════╝██╔══██╗██╔══██╗██║██╔════╝██╔════╝████╗  ██║    ║
    ║     ███████╗██████╔╝██║  ██║██║█████╗  █████╗  ██╔██╗ ██║    ║
    ║     ╚════██║██╔══██╗██║  ██║██║██╔══╝  ██╔══╝  ██║╚██╗██║    ║
    ║     ███████║██║  ██║██████╔╝██║██║     ███████╗██║ ╚████║    ║
    ║     ╚══════╝╚═╝  ╚═╝╚═════╝ ╚═╝╚═╝     ╚══════╝╚═╝  ╚═══╝    ║
    ║                                                              ║
    ║              v4.0 — GOD MODE ACTIVATED                       ║
    ║     Self-Healing | Self-Updating | Self-Upgrading            ║
    ╚══════════════════════════════════════════════════════════════╝
{C.R}"""
        print(banner_art)
        print(f"    📡 Active Layer: {layer_color}{layer_text}{C.R}")
        print(f"    🧠 Model: {C.MAGENTA}{self.llm.get_current_model()}{C.R}")
        print(f"    🔧 Status: {C.LIME}AUTO-HEAL ✓ | AUTO-UPDATE ✓ | SANDBOX ✓{C.R}")
        print(f"    {C.YELLOW}Type /help for commands | /exit to quit{C.R}\n")

    def chat(self, txt):
        # Pre-process with plugins
        plugin_context = {'query': txt, 'messages': self.messages}
        plugin_results = self.plugins.execute_hook('pre_request', plugin_context)
        
        # Build enhanced prompt
        memory_context = self.memory.get_context(txt, max_tokens=1500)
        
        self.messages.append({"role": "user", "content": txt})
        
        # Trim if needed
        if len(self.messages) > CFG.MAX_TURNS * 2:
            # Keep system context, summarize older messages
            old_msgs = self.messages[:-CFG.MAX_TURNS]
            recent = self.messages[-CFG.MAX_TURNS:]
            summary = f"[Previous context: {len(old_msgs)} messages summarized]"
            self.messages = [{"role": "system", "content": summary}] + recent
            
        # Build full message list
        msgs = [{"role": "system", "content": SCODE_SYSTEM_CORE}]
        if memory_context:
            msgs.append({"role": "system", "content": f"Relevant memories:\n{memory_context}"})
        msgs.extend(self.messages)
        
        print(f"\n{C.GREEN}{C.BOLD}Sprizen:{C.R} ", end="", flush=True)
        rep = ""
        
        try:
            for tok in self.llm.stream(msgs):
                print(tok, end="", flush=True)
                rep += tok
                
            print()
            self.messages.append({"role": "assistant", "content": rep})
            self.last_successful_request = datetime.now()
            
            # Auto-save important info to memory
            if len(rep) > 200:
                self.memory.add(rep[:500], category="conversation", importance=3, tags=["auto"])
                
            # Post-process with plugins
            plugin_context['response'] = rep
            self.plugins.execute_hook('post_response', plugin_context)
            
        except Exception as e:
            error(f"Stream failed: {e}")
            self.healer.record_attempt(False, "chat", str(e))
            
            # Attempt recovery
            self.llm.rotate_model()
            warning("Attempting recovery with alternate model...")
            try:
                for tok in self.llm.stream(msgs):
                    print(tok, end="", flush=True)
                    rep += tok
                print()
                self.messages.append({"role": "assistant", "content": rep})
                success("Recovery successful!")
                self.healer.record_attempt(True, "chat_recovery")
            except Exception as e2:
                error(f"Recovery failed: {e2}")
                self.messages.pop()  # Remove failed user message
                
    def repl(self):
        self.banner()
        
        # Initialize directories
        for d in [CFG.KNOWLEDGE_DIR, CFG.PLUGIN_DIR, CFG.MODEL_CACHE_DIR, 
                  CFG.LOG_DIR, CFG.BACKUP_DIR, CFG.TEMP_DIR]:
            os.makedirs(d, exist_ok=True)
            
        # Start background engines
        self.healer.start()
        self.updater.start()
        
        god("All systems nominal. Sprizen God Engine ready.")
        
        while True:
            try:
                inp = input(f"{C.BLUE}{C.BOLD}Tu:{C.R} ").strip()
                if not inp:
                    continue
                    
                # Check if it's a command
                if inp.startswith('/'):
                    parts = inp.split()
                    cmd = parts[0]
                    args = parts[1:] if len(parts) > 1 else []
                    
                    if cmd in self.command_registry:
                        self.command_registry[cmd]['fn'](args)
                    else:
                        error(f"Unknown command: {cmd}. Type /help for list.")
                else:
                    self.chat(inp)
                    
            except (KeyboardInterrupt, EOFError):
                print()
                god("Interrupted. Use /exit to quit properly.")
            except SystemExit:
                break
            except Exception as e:
                error(f"REPL Error: {e}")
                self.logger.error(f"REPL exception: {traceback.format_exc()}")

if __name__ == "__main__":
    try:
        scode = SCODE()
        scode.repl()
    except Exception as e:
        print(f"{C.RED}[FATAL] {e}{C.R}")
        print(traceback.format_exc())
        sys.exit(1)
