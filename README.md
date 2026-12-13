# Image Enhancement in the Frequency Domain

A Python-based digital image processing project that demonstrates image enhancement techniques in both the **frequency domain** and the **spatial domain**. The application provides a graphical user interface (GUI) where users can load images, apply filters, inspect frequency spectra and histograms, add noise, and compare spatial and frequency-domain smoothing.

## Project Overview

Digital images may contain noise, poor contrast, uneven illumination, or details that are difficult to observe. This project explores how frequency-domain filtering and selected spatial-domain techniques can be used to improve image appearance.

The main frequency-domain workflow is:

1. Convert the input image to the frequency domain using the 2D Fast Fourier Transform (FFT).
2. Shift the zero-frequency component to the center of the spectrum.
3. Multiply the shifted spectrum by the selected filter mask.
4. Apply the inverse shift.
5. Convert the result back to the spatial domain using the inverse 2D FFT (IFFT).

The application displays the input image, its spectrum, the filter mask, the processed image, the output spectrum, and a histogram comparison.

## Features

- Load an image from the computer (PNG, JPG/JPEG, BMP, or TIFF).
- Convert images to grayscale and resize large images for display.
- Display the input image's frequency spectrum.
- Apply the following filters:
  - **Gaussian Low-Pass Filter:** preserves low frequencies and smooths fine details.
  - **High-Pass Filter:** suppresses low frequencies and emphasizes edges and fine details.
  - **Band-Pass Filter:** keeps a selected range of frequencies.
  - **Homomorphic Filter:** works on the logarithm of the image to help adjust illumination and emphasize details.
- Apply **Histogram Equalization** in the spatial domain.
- Add Gaussian noise to the input image and reset to the original image.
- Compare a 5×5 spatial average filter with Gaussian frequency-domain low-pass filtering.
- Calculate **PSNR (Peak Signal-to-Noise Ratio)** for comparison against the clean original image.
- Save the processed result as a PNG image.
- Adjust the cutoff frequency parameter, **D0**, using a slider.

## Technologies and Libraries

| Library / Module     | Purpose                                                 |
| -------------------- | ------------------------------------------------------- |
| Python               | Main programming language                               |
| NumPy                | Numerical operations, arrays, FFT and inverse FFT       |
| Pillow (PIL)         | Image loading, conversion, resizing, drawing and saving |
| Tkinter              | Graphical user interface (GUI)                          |
| `os`                 | File and folder path handling                           |
| `time`               | Measuring processing time                               |
| `tkinter.filedialog` | Opening and saving image files                          |
| `tkinter.messagebox` | Displaying application messages                         |

`os`, `time`, and `tkinter` are part of Python's standard library. NumPy and Pillow must be installed.

## Project Structure

```text
Project6/
│
├── project.py       # Main application: processing functions and GUI
├── run.bat          # Windows launcher
├── requirements.txt # External Python dependencies
├── README.md        # Project documentation
│
├── camera.png       # Sample input image
├── uneven.png      # Sample image with uneven illumination
└── lowlight.png    # Sample low-light image
```

## Requirements

- Windows, macOS, or Linux.
- Python 3.9 or later.
- NumPy.
- Pillow.

Tkinter is included with most standard Python installations. On some Linux distributions, it may need to be installed separately through the system package manager.

## Installation and Setup

### Option 1: Windows (quick start)

1. Download or clone this repository.
2. Extract the project folder if it was downloaded as a ZIP file.
3. Install Python from [python.org](https://www.python.org/downloads/).
4. During installation on Windows, enable **Add Python to PATH**.
5. Open the project folder.
6. Double-click `run.bat`.

The batch file installs the required libraries and starts the application.

### Option 2: Run from the terminal

Open a terminal inside the project folder and run:

```bash
python -m pip install -r requirements.txt
python project.py
```

If your system uses the `python3` command, use:

```bash
python3 -m pip install -r requirements.txt
python3 project.py
```

## How to Use the Application

1. Run the application. The sample image `camera.png` loads automatically when it is available in the project folder.
2. Select **Open Image** to load another image.
3. Optionally select **Add Noise** to add Gaussian noise to the original image.
4. Choose a filter from the left panel:
   - Low-Pass
   - High-Pass
   - Band-Pass
   - Homomorphic Filter
   - Histogram Equalization
5. Move the **D0** slider to change the cutoff frequency for the frequency-domain filters. The result is recalculated when a frequency filter has already been selected.
6. Inspect the input image, input spectrum, filter mask, output image, output spectrum, and histogram.
7. Select **Spatial vs Frequency** to compare the spatial average filter and frequency-domain Gaussian low-pass filter.
8. Select **Save Result** to save the processed image as a PNG file.
9. Select **Reset** to return to the original image.

## Main Processing Concepts

### 1. Fourier Transform

The 2D FFT converts the image from the spatial domain into the frequency domain:

```python
F = np.fft.fft2(img)
F = np.fft.fftshift(F)
```

### 2. Frequency-Domain Filtering

The filter mask is multiplied element by element by the shifted Fourier spectrum:

```python
G = F * H
```

### 3. Inverse Fourier Transform

The filtered spectrum is shifted back and transformed into an image:

```python
G = np.fft.ifftshift(G)
result = np.fft.ifft2(G)
```

The real component is used as the output image.

### 4. PSNR

PSNR is used to compare an output image with the clean original image. In general, a higher PSNR indicates a smaller pixel-wise error. The comparison in this project uses the clean original as the reference.

## Notes and Limitations

- Images are converted to grayscale before processing.
- Large images are reduced to fit within a maximum thumbnail size of 400 × 400 pixels.
- The displayed frequency spectrum uses the logarithmic magnitude representation `log(1 + |F|)`.
- The D0 slider controls the cutoff parameter used by the frequency-domain filters.
- PSNR is a numerical comparison metric; it does not always represent perceived visual quality.
- The spatial average implementation uses array rolling, so border pixels wrap around to the opposite side.

  
## Team / Academic Information

**Team Members**
- Member 1: omar ahmed elghamry
- Member 2: omar ehab abdelrheem
- Member 3: omar abdelhakim zakria
- Member 4: omar mostafa hnedak
- Member 5: omar karam abdelhady
- Member 6: omar khalid abdelzaher
- Member 7: mazen ahmed abdelatti
- Member 8: mohamed tarek mostafa mohamed
- Member 9: marwan mohamed salah ahmed
- Member 10: mohamed saleh hussien 


**Course:** [Digital image processing]  
**University:** [suez canal university]   
**Academic Year:** [2026/2027]

## License

This project was developed for educational and academic purposes.
