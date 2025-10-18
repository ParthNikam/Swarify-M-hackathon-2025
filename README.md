# M# Manipal Hackathon 2025

## Project: Swarify 
### (we got placed 7th out of 30 teams)

### Problem statement: 
Design and develop a lightweight application (mobile/web) that can
analyze a user-recorded audio clip of Indian classical or folk music
and convert the melody into Indian notation (Sa Re Ga Ma...) in real
time or post-processing.

### Our Solution: 
Extract pitch tonic and mfcc from audio and run a modified LSTM model on those features to predict swara sequence. <br>


### Problems Encountered and how we worked around: 
* No labeled database for Indian vocal music. Existing datasets are blocked behind academic paywalls or unlabeled and scattered.
* Frequency mapping turns out to be very inaccurate and doesn't work for a mix audio of instrumental and vocal. 
* Raagas played on instruments and sung vocally have different frequencies but similar multiplication factor for their corresponding swaras. 
* We had to filter and separate audio from vocal sounds for the training dataset.
* Implemented a TDNN + BiLSTM model for context aware string prediction (although it didn't really work cause we didn't have enough data and probably did do hyperparameter tuning properly - we're just a bunch of noobs u_u)
* Had implemented a function to map predicted swaras to raagas but didn't end up using it for the final presentation. 


### About our project: 
* Frontend: Sveltekit<br>
* Backend: Python (FastAPI)<br>
* ML Models: Python (Tensorflow)<br>

