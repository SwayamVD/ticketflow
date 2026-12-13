"""
Connection Health Check Script
Verifies that all required services are running before starting the application.
Checks: MongoDB, ChromaDB, Ollama, ML Models
"""

import os
import sys
from pathlib import Path

# Color codes for terminal output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"


def check_mongodb():
    """Check if MongoDB is running and accessible."""
    print(f"\n{BLUE}[1/4] Checking MongoDB...{RESET}")
    try:
        from motor.motor_asyncio import AsyncIOMotorClient
        import asyncio
        
        MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
        
        async def test_connection():
            client = AsyncIOMotorClient(MONGO_URL, serverSelectionTimeoutMS=3000)
            try:
                # Ping the server
                await client.admin.command('ping')
                # Get server info
                info = await client.server_info()
                version = info.get('version', 'unknown')
                return True, version
            except Exception as e:
                return False, str(e)
            finally:
                client.close()
        
        result, info = asyncio.run(test_connection())
        if result:
            print(f"{GREEN}✓ MongoDB is running{RESET}")
            print(f"  URL: {MONGO_URL}")
            print(f"  Version: {info}")
            return True
        else:
            print(f"{RED}✗ MongoDB connection failed{RESET}")
            print(f"  Error: {info}")
            return False
            
    except ImportError:
        print(f"{RED}✗ motor/pymongo not installed{RESET}")
        print("  Run: pip install motor pymongo")
        return False
    except Exception as e:
        print(f"{RED}✗ MongoDB check failed: {e}{RESET}")
        return False


def check_chromadb():
    """Check if ChromaDB is accessible and initialized."""
    print(f"\n{BLUE}[2/4] Checking ChromaDB...{RESET}")
    try:
        import chromadb
        from chromadb.config import Settings
        
        # Path to ChromaDB data
        db_path = Path(__file__).parent / "chroma_data"
        
        # Try to connect to ChromaDB
        client = chromadb.PersistentClient(
            path=str(db_path),
            settings=Settings(anonymized_telemetry=False),
        )
        
        # Try to get or create collection
        collection = client.get_or_create_collection(
            name="resolved_tickets",
            metadata={"hnsw:space": "cosine"},
        )
        
        # Get collection size
        count = collection.count()
        
        print(f"{GREEN}✓ ChromaDB is accessible{RESET}")
        print(f"  Path: {db_path}")
        print(f"  Collection: resolved_tickets")
        print(f"  Documents: {count}")
        
        # Check if embedding model is available
        try:
            # Test embedding by querying (triggers model download if needed)
            if count > 0:
                collection.query(query_texts=["test"], n_results=1)
                print(f"{GREEN}✓ Embedding model loaded{RESET}")
            else:
                print(f"{YELLOW}⚠ No documents yet - embedding model will load on first use{RESET}")
        except Exception as e:
            print(f"{YELLOW}⚠ Embedding model check: {str(e)[:100]}{RESET}")
        
        return True
        
    except ImportError:
        print(f"{RED}✗ chromadb not installed{RESET}")
        print("  Run: pip install chromadb")
        return False
    except Exception as e:
        print(f"{RED}✗ ChromaDB check failed: {e}{RESET}")
        return False


def check_ollama():
    """Check if Ollama is running and the configured model is available."""
    print(f"\n{BLUE}[3/4] Checking Ollama...{RESET}")
    try:
        import httpx
        
        OLLAMA_BASE = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1")
        
        # Check if Ollama server is running
        try:
            response = httpx.get(f"{OLLAMA_BASE}/api/tags", timeout=3.0)
            response.raise_for_status()
            data = response.json()
            
            print(f"{GREEN}✓ Ollama server is running{RESET}")
            print(f"  URL: {OLLAMA_BASE}")
            
            # Check if the configured model is available
            models = data.get("models", [])
            model_names = [m.get("name", "").split(":")[0] for m in models]
            
            if models:
                print(f"  Available models: {', '.join(model_names[:5])}")
                if len(models) > 5:
                    print(f"  ... and {len(models) - 5} more")
            
            configured_model_base = OLLAMA_MODEL.split(":")[0]
            if configured_model_base in model_names:
                print(f"{GREEN}✓ Configured model '{OLLAMA_MODEL}' is available{RESET}")
                return True
            else:
                print(f"{YELLOW}⚠ Configured model '{OLLAMA_MODEL}' not found{RESET}")
                print(f"  Run: ollama pull {OLLAMA_MODEL}")
                return False
                
        except httpx.ConnectError:
            print(f"{RED}✗ Cannot connect to Ollama server{RESET}")
            print(f"  URL: {OLLAMA_BASE}")
            print(f"  Is Ollama running? Start it with: ollama serve")
            return False
        except httpx.TimeoutException:
            print(f"{RED}✗ Ollama server timeout{RESET}")
            return False
        except Exception as e:
            print(f"{RED}✗ Ollama check failed: {e}{RESET}")
            return False
            
    except ImportError:
        print(f"{RED}✗ httpx not installed{RESET}")
        print("  Run: pip install httpx")
        return False


def check_ml_models():
    """Check if ML classifier models are available."""
    print(f"\n{BLUE}[4/4] Checking ML Models...{RESET}")
    try:
        import joblib
        
        artifacts_dir = Path(__file__).parent / "ml" / "artifacts"
        vectorizer_path = artifacts_dir / "vectorizer.pkl"
        model_path = artifacts_dir / "model.pkl"
        
        vectorizer_exists = vectorizer_path.exists()
        model_exists = model_path.exists()
        
        if vectorizer_exists and model_exists:
            print(f"{GREEN}✓ ML models found{RESET}")
            print(f"  Vectorizer: {vectorizer_path}")
            print(f"  Model: {model_path}")
            
            # Try to load them
            try:
                vectorizer = joblib.load(vectorizer_path)
                model = joblib.load(model_path)
                print(f"{GREEN}✓ ML models loaded successfully{RESET}")
                print(f"  Categories: {', '.join(model.classes_)}")
                return True
            except Exception as e:
                print(f"{YELLOW}⚠ ML models found but failed to load: {e}{RESET}")
                return False
        else:
            print(f"{YELLOW}⚠ ML models not found{RESET}")
            if not vectorizer_exists:
                print(f"  Missing: {vectorizer_path}")
            if not model_exists:
                print(f"  Missing: {model_path}")
            print(f"  Run: python ml/train_classifier.py")
            return False
            
    except ImportError:
        print(f"{RED}✗ joblib not installed{RESET}")
        print("  Run: pip install joblib scikit-learn")
        return False
    except Exception as e:
        print(f"{RED}✗ ML model check failed: {e}{RESET}")
        return False


def main():
    """Run all connection checks."""
    print(f"{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}  TicketFlow - Service Health Check{RESET}")
    print(f"{BLUE}{'='*60}{RESET}")
    
    # Load .env if it exists
    env_path = Path(__file__).parent / ".env"
    if env_path.exists():
        print(f"\n{BLUE}Loading environment from .env{RESET}")
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    if "=" in line:
                        key, value = line.split("=", 1)
                        os.environ[key.strip()] = value.strip()
    
    results = {
        "MongoDB": check_mongodb(),
        "ChromaDB": check_chromadb(),
        "Ollama": check_ollama(),
        "ML Models": check_ml_models(),
    }
    
    # Summary
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}  Summary{RESET}")
    print(f"{BLUE}{'='*60}{RESET}")
    
    for service, status in results.items():
        status_icon = f"{GREEN}✓{RESET}" if status else f"{RED}✗{RESET}"
        print(f"{status_icon} {service}")
    
    all_passed = all(results.values())
    critical_passed = results["MongoDB"] and results["ChromaDB"]
    
    print(f"\n{BLUE}{'='*60}{RESET}")
    
    if all_passed:
        print(f"{GREEN}✓ All services are ready!{RESET}")
        print(f"\nYou can start the application:")
        print(f"  cd backend")
        print(f"  uvicorn main:app --reload")
        return 0
    elif critical_passed:
        print(f"{YELLOW}⚠ Core services are ready, but some optional services are unavailable{RESET}")
        print(f"\nYou can start the application, but some features may not work:")
        if not results["Ollama"]:
            print(f"  - AI analysis will be unavailable (Ollama offline)")
        if not results["ML Models"]:
            print(f"  - Ticket classification will use keyword fallback (ML models missing)")
        print(f"\nTo start anyway:")
        print(f"  cd backend")
        print(f"  uvicorn main:app --reload")
        return 1
    else:
        print(f"{RED}✗ Critical services are not ready{RESET}")
        print(f"\nFix the issues above before starting the application.")
        return 2


if __name__ == "__main__":
    sys.exit(main())
