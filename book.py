import os
import torch
import clip
import shutil
from PIL import Image, UnidentifiedImageError

def main():
    # ==== Ask user for input paths ====
    input_dir = input("Enter the path of the main folder (with subfolders of book images): ").strip()
    sample_dir = input("Enter the path of the sample folder (with GOOD images): ").strip()
    output_dir = input("Enter the path of the output folder (to save GOOD images): ").strip()
    threshold = 0.27   # similarity threshold (tune this value)

    # ==== Load CLIP model ====
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model, preprocess = clip.load("ViT-B/32", device=device, jit=False)

    # ==== Load sample images ====
    sample_features = []
    for file in os.listdir(sample_dir):
        if file.lower().endswith((".jpg", ".jpeg", ".png")):
            try:
                img = Image.open(os.path.join(sample_dir, file)).convert("RGB")
                img = preprocess(img).unsqueeze(0).to(device)
                with torch.no_grad():
                    feature = model.encode_image(img)
                sample_features.append(feature / feature.norm(dim=-1, keepdim=True))
            except UnidentifiedImageError:
                print(f"⚠️ Skipping unreadable sample: {file}")

    if not sample_features:
        print("❌ No valid sample images found. Please check your sample folder.")
        return

    # Average feature of samples
    sample_features = torch.cat(sample_features, dim=0)
    avg_feature = sample_features.mean(dim=0, keepdim=True)

    # ==== Process all folders ====
    for root, dirs, files in os.walk(input_dir):
        for file in files:
            if file.lower().endswith((".jpg", ".jpeg", ".png")):
                img_path = os.path.join(root, file)
                try:
                    img = Image.open(img_path).convert("RGB")
                    img = preprocess(img).unsqueeze(0).to(device)

                    with torch.no_grad():
                        feature = model.encode_image(img)
                    feature = feature / feature.norm(dim=-1, keepdim=True)

                    # cosine similarity
                    similarity = (feature @ avg_feature.T).item()

                    if similarity < threshold:  
                        os.remove(img_path)   # delete bad image
                        print(f"🗑️ Deleted: {img_path}")
                    else:
                        # keep good image -> copy to output_dir (preserve folder structure)
                        rel_path = os.path.relpath(img_path, input_dir)
                        save_path = os.path.join(output_dir, rel_path)
                        os.makedirs(os.path.dirname(save_path), exist_ok=True)
                        shutil.copy2(img_path, save_path)
                        print(f"✅ Saved: {save_path}")
                except UnidentifiedImageError:
                    print(f"⚠️ Skipping unreadable image: {img_path}")
                except Exception as e:
                    print(f"⚠️ Error with {img_path}: {e}")

    print("🎉 Filtering completed! Good images are saved in the output folder.")

if __name__ == "__main__":
    main()
