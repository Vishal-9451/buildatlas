try:
    import pymongo
    import streamlit
    from dotenv import load_dotenv
    print("✅ ALL MODULES INSTALLED!")
    print("pymongo version:", pymongo.version)
except ImportError as e:
    print("❌ Missing module:", e)