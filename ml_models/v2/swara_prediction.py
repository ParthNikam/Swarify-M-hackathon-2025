import os
import numpy as np
import crepe
import librosa
import tensorflow as tf
from tensorflow.keras.models import load_model
from tensorflow.keras import backend as K
import joblib

# --- Configuration (Must match the training script) ---
SAMPLE_RATE = 16000
MAX_LEN_SECONDS = 15
HOP_LENGTH = int(SAMPLE_RATE * 0.010) # 10ms hop
N_FFT = 2048
N_MFCC = 20 # Number of MFCCs to extract
FEATURE_DIM = N_MFCC + 2 # MFCCs + pitch + confidence

# Calculate max frame length based on librosa's behavior
MAX_LEN_FRAMES = int(np.floor((MAX_LEN_SECONDS * SAMPLE_RATE) / HOP_LENGTH)) + 1

# --- Step 1: Feature Extraction (Copied from training script) ---

def extract_features_for_ctc(file_path):
    """
    Extracts a combined feature set of MFCCs and CREPE pitch from an audio file.
    This function must be identical to the one used for training.
    """
    try:
        audio, _ = librosa.load(file_path, sr=SAMPLE_RATE, mono=True)

        # Pad or truncate audio to the max length
        target_len = int(MAX_LEN_SECONDS * SAMPLE_RATE)
        if len(audio) > target_len:
            audio = audio[:target_len]
        else:
            audio = np.pad(audio, (0, target_len - len(audio)), 'constant')

        # 1. Extract MFCCs for timbre information
        mfccs = librosa.feature.mfcc(y=audio, sr=SAMPLE_RATE, n_mfcc=N_MFCC, n_fft=N_FFT, hop_length=HOP_LENGTH)
        mfccs = mfccs.T  # Transpose to have (time, features)

        # 2. Extract pitch and confidence using CREPE
        _, frequency, confidence, _ = crepe.predict(
            audio, sr=SAMPLE_RATE, viterbi=True, verbose=0, model_capacity="tiny"
        )

        # Reshape for concatenation
        frequency = frequency.reshape(-1, 1)
        confidence = confidence.reshape(-1, 1)

        # Truncate to the same length as MFCCs (can differ by a frame)
        min_len = min(len(mfccs), len(frequency))
        mfccs = mfccs[:min_len, :]
        frequency = frequency[:min_len, :]
        confidence = confidence[:min_len, :]

        # 3. Combine and normalize features
        combined_features = np.concatenate([mfccs, frequency, confidence], axis=1)
        
        # Normalize using the same method as in training
        combined_features = (combined_features - np.mean(combined_features, axis=0)) / (np.std(combined_features, axis=0) + 1e-9)
        
        # Pad feature sequence to the max frame length
        if combined_features.shape[0] < MAX_LEN_FRAMES:
             pad_width = MAX_LEN_FRAMES - combined_features.shape[0]
             combined_features = np.pad(combined_features, ((0, pad_width), (0, 0)), 'constant')
        elif combined_features.shape[0] > MAX_LEN_FRAMES:
            combined_features = combined_features[:MAX_LEN_FRAMES, :]

        return combined_features
    except Exception as e:
        print(f"Error processing {os.path.basename(file_path)}: {e}")
        return None


# --- Step 2: Prediction and Decoding ---

def predict_sequence(model_path, char_map_path, audio_file_path):
    """
    Loads the trained model and predicts the swara sequence for a single audio file.
    
    Args:
        model_path (str): Path to the saved .h5 model file.
        char_map_path (str): Path to the saved .joblib character map file.
        audio_file_path (str): Path to the new .wav file to predict.
    """
    if not os.path.exists(audio_file_path):
        print(f"Error: Audio file not found at {audio_file_path}")
        return

    print("--- Loading Model and Character Map ---")
    try:
        # We need the full model for the prediction logic, not just weights
        prediction_model = load_model(model_path, compile=False,safe_mode=False)
        char_map = joblib.load(char_map_path)
        # Create a reverse mapping from integers to characters
        num_to_char = {v: k for k, v in char_map.items() if k != '<BLANK>'}
        print("Model and character map loaded successfully.")
    except Exception as e:
        print(f"Error loading model or char_map: {e}")
        return
        
    print(f"\n--- Processing Audio File: {os.path.basename(audio_file_path)} ---")
    # Extract features from the new audio file
    features = extract_features_for_ctc(audio_file_path)
    
    if features is None:
        print("Could not process the audio file.")
        return

    # Add a batch dimension for the model's input shape (1, time_steps, features)
    prediction_input = np.expand_dims(features, axis=0)
    
    print("--- Making Prediction ---")
    # Get the raw prediction from the model
    prediction = prediction_model.predict(prediction_input)
    
    # --- CTC Decoding ---
    # The input length to the CTC decoder is the number of time steps
    # after the convolutional and pooling layers.
    # Conv1D (strides=2) -> downsamples by 2
    # MaxPool1D (pool_size=2) -> downsamples by 2
    # Total downsampling factor = 4
    input_len = np.array([prediction.shape[1]])

    # Use Keras' CTC decoder to find the most likely sequence
    decoded_prediction, log_prob = K.ctc_decode(
        prediction, 
        input_length=input_len, 
        greedy=False,         # Use beam search for better results
        beam_width=100
    )
    
    # Convert the decoded tensor to a numpy array
    decoded_prediction = K.get_value(decoded_prediction[0])
    
    # Convert the sequence of integers back to characters
    predicted_text = ''.join([num_to_char.get(x, '') for x in decoded_prediction[0]])
    
    print("\n--- Prediction Result ---")
    print(f"Predicted Sequence: '{predicted_text}'")


# --- Main Execution Block ---

if __name__ == "__main__":
    # 1. SET THE PATH TO YOUR SAVED MODEL
    MODEL_FILE = "swara_identification_ctc_model.h5"

    # 2. SET THE PATH TO YOUR SAVED CHARACTER MAP
    CHAR_MAP_FILE = "char_map_ctc_mfcc.joblib"

    # 3. SET THE PATH TO THE NEW AUDIO FILE YOU WANT TO PREDICT
    AUDIO_TO_PREDICT = "/home/clumsyoof/clumsy_v1/untitled/1/1/" # <-- IMPORTANT: CHANGE THIS

    # Run the prediction
    predict_sequence(MODEL_FILE, CHAR_MAP_FILE, AUDIO_TO_PREDICT)

