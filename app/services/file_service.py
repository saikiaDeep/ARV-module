import os
from app.config import DOCS_BASE_DIR

def get_document_paths_from_drive(reference_no: str):
    """Get document paths for a candidate based on their reference number."""
    base_dir = DOCS_BASE_DIR
    if not os.path.isdir(base_dir):
        print(f"Error: Base directory not found at: {base_dir}")
        return []

    target_folder = os.path.join(base_dir, str(reference_no))
    if not os.path.isdir(target_folder):
        print(f"Error: Folder not found: {target_folder}")
        return []

    # Find first subfolder
    inner_folder_path = None
    for item in os.listdir(target_folder):
        item_path = os.path.join(target_folder, item)
        if os.path.isdir(item_path):
            inner_folder_path = item_path
            break

    if not inner_folder_path:
        print(f"Error: No subfolder found in {target_folder}")
        return []

    document_paths = []
    try:
        for doc_name in os.listdir(inner_folder_path):
            doc_path = os.path.join(inner_folder_path, doc_name)
            if os.path.isfile(doc_path):
                document_paths.append(doc_path)
    except Exception as e:
        print(f"Error scanning folder {inner_folder_path}: {e}")
        return []

    return document_paths
