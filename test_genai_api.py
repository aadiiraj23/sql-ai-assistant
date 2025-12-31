from dotenv import load_dotenv
import os

load_dotenv()

from google import genai

client = genai.Client(api_key=os.getenv('GOOGLE_API_KEY'))

# Check models
print("Models available:")
try:
    models = list(client.models.list())
    for m in models[:5]:
        print(f"  - {m.name if hasattr(m, 'name') else m}")
except Exception as e:
    print(f"Error listing models: {e}")

# Check chats
print("\nChat methods:")
print([a for a in dir(client.chats) if not a.startswith('_')])

# Try a simple generate
print("\nTrying client.chats.create with 'text':")
try:
    response = client.chats.create(
        model="gemini-2.0-flash",
        text="Say hello"
    )
    print(f"Response type: {type(response)}")
    print(f"Response: {response}")
except Exception as e:
    print(f"Error with text: {e}")
    import inspect
    sig = inspect.signature(client.chats.create)
    print(f"Signature: {sig}")
