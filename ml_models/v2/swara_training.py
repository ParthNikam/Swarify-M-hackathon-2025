import os
import glob
import numpy as np
import crepe
import librosa
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import tensorflow as tf
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, Conv1D, Bidirectional, LSTM, Dense, Dropout, BatchNormalization, Lambda, MaxPooling1D, TimeDistributed
from tensorflow.keras.callbacks import ReduceLROnPlateau, EarlyStopping
from tensorflow.keras.optimizers import Adam
from tensorflow.keras import backend as K
import joblib
import matplotlib.pyplot as plt
from tensorflow.keras.layers import GaussianNoise
import seaborn as sns

# --- Configuration ---
# 1. IMPORTANT: SET YOUR DATASET PATH HERE
DATASET_PATH = "/content/drive/MyDrive/untitled"

# 2. Model & Audio Parameters
SAMPLE_RATE = 16000
MAX_LEN_SECONDS = 15
HOP_LENGTH = int(SAMPLE_RATE * 0.010) # 10ms hop, to match CREPE's frame rate
N_FFT = 2048
N_MFCC = 20 # Number of MFCCs to extract

# Calculate frame counts based on librosa's behavior
MAX_LEN_FRAMES = int(np.floor((MAX_LEN_SECONDS * SAMPLE_RATE) / HOP_LENGTH)) + 1

BATCH_SIZE = 8
# MODIFIED: New feature dimension (MFCCs + pitch + confidence)
FEATURE_DIM = N_MFCC + 2

# --- Step 1: Data Pre-processing for CTC (New Feature Engineering) ---

def extract_features_for_ctc(file_path, phrase_label):
    """
    Extracts a combined feature set of MFCCs (for timbre) and CREPE pitch.
    """
    try:
        audio, _ = librosa.load(file_path, sr=SAMPLE_RATE, mono=True)

        target_len = int(MAX_LEN_SECONDS * SAMPLE_RATE)
        if len(audio) > target_len:
            audio = audio[:target_len]
        else:
            audio = np.pad(audio, (0, target_len - len(audio)), 'constant')

        # 1. Extract MFCCs for timbre information
        mfccs = librosa.feature.mfcc(y=audio, sr=SAMPLE_RATE, n_mfcc=N_MFCC, n_fft=N_FFT, hop_length=HOP_LENGTH)
        mfccs = mfccs.T # Transpose to have (time, features)

        # 2. Extract pitch and confidence using CREPE
        _, frequency, confidence, _ = crepe.predict(
            audio, sr=SAMPLE_RATE, viterbi=True, verbose=0, model_capacity="tiny" # Use tiny model for speed
        )

        # Reshape for concatenation
        frequency = frequency.reshape(-1, 1)
        confidence = confidence.reshape(-1, 1)

        # Truncate to the same length as MFCCs (they can differ by 1 frame)
        min_len = min(len(mfccs), len(frequency))
        mfccs = mfccs[:min_len, :]
        frequency = frequency[:min_len, :]
        confidence = confidence[:min_len, :]

        # 3. Combine features: MFCCs + pitch + confidence
        combined_features = np.concatenate([mfccs, frequency, confidence], axis=1)

        if combined_features.shape[0] > MAX_LEN_FRAMES:
            combined_features = combined_features[:MAX_LEN_FRAMES, :]

        clean_label = "".join([char for char in phrase_label if char != '.'])
        combined_features =(combined_features-np.mean(combined_features,axis=0))/ (np.std(combined_features, axis=0) + 1e-9)
        return combined_features, clean_label
    except Exception as e:
        print(f"Error processing {os.path.basename(file_path)}: {e}")
        return None, None

def preprocess_and_cache_ctc_data(all_file_label_pairs, base_path):
    """
    Processes all audio files into feature sequences and caches them.
    """
    print("Starting one-time data pre-processing for CTC with MFCC+Pitch features...")

    all_features = []
    all_labels = []
    all_label_lengths = []

    for i, (file_path, phrase_label) in enumerate(all_file_label_pairs):
        features, label = extract_features_for_ctc(file_path, phrase_label)
        if features is not None:
            # Pad features here to ensure consistent shape before stacking
            pad_width = MAX_LEN_FRAMES - features.shape[0]
            if pad_width > 0:
                features = np.pad(features, ((0, pad_width), (0, 0)), 'constant')

            all_features.append(features)
            all_labels.append(label)
            all_label_lengths.append(len(label))
        print(f"Processed file {i + 1}/{len(all_file_label_pairs)}", end='\r')

    print("\n\nCreating character-to-integer mapping...")

    all_chars = sorted(list(set("".join(all_labels))))
    char_map = {char: i for i, char in enumerate(all_chars)}
    blank_index = len(all_chars)
    char_map['<BLANK>'] = blank_index

    max_label_len = max([len(label) for label in all_labels])
    padded_labels = []
    for label in all_labels:
        encoded = [char_map[char] for char in label]
        pad_width = max_label_len - len(encoded)
        padded_labels.append(np.pad(encoded, (0, pad_width), 'constant', constant_values=blank_index))

    X = np.array(all_features)
    y = np.array(padded_labels)
    label_lengths = np.array(all_label_lengths)

    print("Saving processed data and character map to disk...")
    np.savez(os.path.join(base_path, 'processed_data_ctc_mfcc.npz'), X=X, y=y, label_lengths=label_lengths)
    joblib.dump(char_map, os.path.join(base_path, 'char_map_ctc_mfcc.joblib'))

    print("Pre-processing and caching complete.")
    return X, y, label_lengths, char_map

# --- Step 2: Define the CTC Model Architecture ---

def build_ctc_model(input_shape=(None, 22), num_classes=14):
    """
    Builds a CTC-based CRNN model for sequence prediction.

    Args:
        input_shape: tuple, (time_steps, num_features)
        num_classes: int, number of output classes (including blank)
    """

    # ----- Inputs -----
    input_data = Input(name='the_input', shape=input_shape, dtype='float32')
    labels = Input(name='the_labels', shape=(None,), dtype='float32')
    input_length = Input(name='input_length', shape=(1,), dtype='int64')
    label_length = Input(name='label_length', shape=(1,), dtype='int64')

    # ----- Convolution + Pooling -----
    x = GaussianNoise(0.01)(input_data)
    x = Conv1D(256, 5, strides=2, padding='same', activation='relu')(x)
    x = BatchNormalization()(x)
    x = MaxPooling1D(pool_size=2)(x)  # Downsample ×4 in time

    # ----- BiLSTM stack with dropout -----
    for i in range(3):
        x = Bidirectional(LSTM(256, return_sequences=True), name=f"bilstm_{i+1}")(x)
        x = BatchNormalization(name=f"bn_{i+1}")(x)
        x = Dropout(0.4, name=f"dropout_{i+1}")(x)

    # ----- Dense + temperature softmax -----
    def softmax_temperature(t, temp=1.5):
        return tf.nn.softmax(t / temp)

    y_pred = TimeDistributed(Dense(num_classes), name='dense_output')(x)
    y_pred = Lambda(lambda t: softmax_temperature(t, 1.5), name='softmax')(y_pred)

    # ----- CTC Loss -----
    def ctc_lambda_func(args):
        y_pred, labels, input_length, label_length = args
        return K.ctc_batch_cost(labels, y_pred, input_length, label_length)

    loss_out = Lambda(ctc_lambda_func, name='ctc')(
        [y_pred, labels, input_length, label_length]
    )

    # ----- Models -----
    training_model = Model(
        inputs=[input_data, labels, input_length, label_length],
        outputs=loss_out
    )

    prediction_model = Model(inputs=input_data, outputs=y_pred)

    opt = tf.keras.optimizers.Adam(learning_rate=1e-4, clipnorm=5.0)
    training_model.compile(optimizer=opt, loss={'ctc': lambda y_true, y_pred: y_pred})

    return training_model, prediction_model

# --- Step 3: Prediction and Decoding ---

def predict_on_unseen_file(file_path, model, char_map):
    """
    Predicts the swara sequence for a single audio file using CTC decoding.
    """
    print(f"\n--- Predicting on: {os.path.basename(file_path)} ---")

    num_to_char = {v: k for k, v in char_map.items() if k != '<BLANK>'}

    try:
        features, _ = extract_features_for_ctc(file_path, "unseen")
        if features is None:
            print("Could not process the file.")
            return

        # Pad features for prediction
        pad_width = MAX_LEN_FRAMES - features.shape[0]
        if pad_width > 0:
            features = np.pad(features, ((0, pad_width), (0, 0)), 'reflect')

        prediction_input = np.expand_dims(features, axis=0)
        prediction = model.predict(prediction_input)

        print("prediction output shape:",prediction.shape)

        

        input_length=np.array([prediction.shape[1]],dtype=np.int32).reshape(-1)##this thing gibs a problemo
        print("input len value:",input_length,"shape:",input_length.shape)

        decoded_prediction, log_prob = K.ctc_decode(
          prediction,
          input_length,
          greedy=False,
          beam_width=10  # explore more possible sequences
        )

        decoded_prediction = K.get_value(decoded_prediction[0])

        predicted_text = ''.join([num_to_char.get(x, '') for x in decoded_prediction[0]if x in num_to_char])

        print(f" Predicted Sequence: '{predicted_text}'")
    except Exception as e:
          print(f"❌ Error predicting on {file_path}: {e}")





# --- Main Execution Block ---

if __name__ == "__main__":

    data_cache_path = os.path.join(DATASET_PATH, 'processed_data_ctc_mfcc.npz')
    char_map_path = os.path.join(DATASET_PATH, 'char_map_ctc_mfcc.joblib')

    data_loaded_from_cache = False
    if os.path.exists(data_cache_path) and os.path.exists(char_map_path):
        print("Loading pre-processed data from cache...")
        cached_data = np.load(data_cache_path)
        if 'label_lengths' in cached_data:
            X, y, label_lengths = cached_data['X'], cached_data['y'], cached_data['label_lengths']
            char_map = joblib.load(char_map_path)
            data_loaded_from_cache = True
        else:
            print("Cache file is outdated. It will be regenerated.")

    if not data_loaded_from_cache:
        print("Cache not found or is outdated. Starting file discovery...")
        all_file_label_pairs = []
        master_folders = [d.path for d in os.scandir(DATASET_PATH) if d.is_dir()]
        for master_folder_path in master_folders:
            sub_folders = [d.path for d in os.scandir(master_folder_path) if d.is_dir()]
            for sub_folder_path in sub_folders:
                txt_file = glob.glob(os.path.join(sub_folder_path, "*.txt"))
                segments_dir = glob.glob(os.path.join(sub_folder_path, "segments/"))
                if not txt_file or not segments_dir: continue
                with open(txt_file[0], 'r') as f: current_labels = [l.strip() for l in f if l.strip()]
                segment_files = sorted(glob.glob(os.path.join(segments_dir[0], "*.wav")))
                if len(current_labels) != len(segment_files): continue
                all_file_label_pairs.extend(zip(segment_files, current_labels))

        if not all_file_label_pairs:
            raise ValueError("CRITICAL: No audio files were found.")

        X, y, label_lengths, char_map = preprocess_and_cache_ctc_data(all_file_label_pairs, DATASET_PATH)

    num_classes = len(char_map)
    print(f"\nDataset loaded. Total phrases: {len(X)}. Vocabulary size: {num_classes}")

    X_train, X_val, y_train, y_val, train_label_length, val_label_length = train_test_split(
        X, y, label_lengths, test_size=0.1, random_state=42
    )

    # MODIFIED: Input length calculation must match new pooling layer
    train_input_length = np.ones(len(X_train)) * (X_train.shape[1] // 4) 
    val_input_length = np.ones(len(X_val)) * (X_val.shape[1] // 4)

    train_inputs = {
        'the_input': X_train,
        'the_labels': y_train,
        'input_length': train_input_length,
        'label_length': train_label_length,
    }
    val_inputs = {
        'the_input': X_val,
        'the_labels': y_val,
        'input_length': val_input_length,
        'label_length': val_label_length,
    }

    training_model, prediction_model = build_ctc_model(
        input_shape=(MAX_LEN_FRAMES, FEATURE_DIM), num_classes=len(char_map)
    )
    print("Training input length sample:", train_input_length[0])

    optimizer = Adam(learning_rate=5e-5, clipnorm=1.0)
    training_model.compile(optimizer=optimizer, loss={'ctc': lambda y_true, y_pred: y_pred})

    training_model.summary()

    print("\nStarting model training...")
    reduce_lr = ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=3, min_lr=1e-6, verbose=1)
    early_stopping = EarlyStopping(monitor='val_loss', patience=40, restore_best_weights=True, verbose=1)
    training_model.load_weights("/content/swara_identification_ctc_model.h5")

    # Reduce learning rate for gentle fine-tuning
    training_model.optimizer.learning_rate.assign(1e-4)
    training_model.fit(
        train_inputs, np.zeros(len(X_train)),
        validation_data=(val_inputs, np.zeros(len(X_val))),
        epochs=150,
        batch_size=BATCH_SIZE,
        callbacks=[reduce_lr, early_stopping]
    )

    print("\nTraining complete!")
    prediction_model.save("swara_identification_ctc_model.h5")
    
   
