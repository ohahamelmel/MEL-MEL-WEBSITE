#!/usr/bin/env python3
"""
Generate PNG flowchart from Mermaid diagram using mermaid.ink API
"""
import urllib.request
import urllib.parse
import base64
import sys

def generate_png_from_mermaid(mmd_file, output_file):
    """Generate PNG from Mermaid file using mermaid.ink API"""
    
    # Read the mermaid file
    with open(mmd_file, 'r', encoding='utf-8') as f:
        mermaid_code = f.read()
    
    # Encode the mermaid code
    encoded = base64.urlsafe_b64encode(mermaid_code.encode('utf-8')).decode('utf-8')
    
    # Create the API URL
    api_url = f"https://mermaid.ink/img/{encoded}"
    
    print(f"Requesting PNG from mermaid.ink API...")
    print(f"Output file: {output_file}")
    
    try:
        # Download the PNG
        urllib.request.urlretrieve(api_url, output_file)
        print(f"✓ Successfully generated {output_file}")
        return True
    except Exception as e:
        print(f"✗ Error generating PNG: {e}")
        print("\nTrying alternative method...")
        return False

def generate_png_alternative(mmd_file, output_file):
    """Alternative method using direct API call"""
    import requests
    
    try:
        with open(mmd_file, 'r', encoding='utf-8') as f:
            mermaid_code = f.read()
        
        # Try using mermaid.ink API with POST
        api_url = "https://mermaid.ink/api/v2/png"
        payload = {
            "code": mermaid_code,
            "mermaid": {"theme": "default"}
        }
        
        response = requests.post(api_url, json=payload, timeout=30)
        
        if response.status_code == 200:
            with open(output_file, 'wb') as f:
                f.write(response.content)
            print(f"✓ Successfully generated {output_file}")
            return True
        else:
            print(f"✗ API returned status {response.status_code}")
            return False
            
    except ImportError:
        print("Note: requests library not available. Using urllib method.")
        return False
    except Exception as e:
        print(f"✗ Alternative method failed: {e}")
        return False

if __name__ == "__main__":
    mmd_file = "flowchart.mmd"
    output_file = "flowchart.png"
    
    # Try primary method
    if not generate_png_from_mermaid(mmd_file, output_file):
        # Try alternative method
        generate_png_alternative(mmd_file, output_file)


