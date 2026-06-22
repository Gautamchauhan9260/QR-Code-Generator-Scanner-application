"""
QR Code Scanner Module for QR Master
Handles QR code scanning from image files and webcam.
"""

import cv2 # type: ignore
import numpy as np # type: ignore
from PIL import Image # type: ignore
from typing import Optional, Tuple, List
import threading


class _DecodedQR:
    """Small adapter matching the parts of pyzbar's result used below."""

    def __init__(self, data, points=None):
        self.data = data.encode("utf-8")
        self.polygon = [] if points is None else [
            type("Point", (), {"x": int(point[0]), "y": int(point[1])})()
            for point in points
        ]


class _OpenCVDecoder:
    @staticmethod
    def decode(image):
        detector = cv2.QRCodeDetector()
        data, points, _ = detector.detectAndDecode(image)
        if not data:
            return []
        polygon = points[0] if points is not None else None
        return [_DecodedQR(data, polygon)]


pyzbar = _OpenCVDecoder()


class QRCodeScanner:
    """Scans QR codes from images and webcam."""
    
    def __init__(self):
        """Initialize QR Code Scanner."""
        self.is_scanning = False
        self.scan_thread = None
        self.last_scan_result = None
    
    def scan_image(self, image_path: str) -> Optional[str]:
        """
        Scan QR code from an image file.
        
        Args:
            image_path (str): Path to the image file
        
        Returns:
            Optional[str]: Decoded QR code data, or None if not found
        """
        try:
            # Read image
            image = cv2.imread(image_path)
            
            if image is None:
                raise ValueError(f"Could not read image from {image_path}")
            
            # Decode QR code
            decoded_objects = pyzbar.decode(image)
            
            if decoded_objects:
                # Return data from first QR code found
                qr_data = decoded_objects[0].data.decode('utf-8')
                self.last_scan_result = qr_data
                return qr_data
            
            return None
        
        except Exception as e:
            raise Exception(f"Error scanning image: {e}")
    
    def scan_image_pil(self, pil_image: Image.Image) -> Optional[str]:
        """
        Scan QR code from a PIL Image object.
        
        Args:
            pil_image (Image.Image): PIL Image object
        
        Returns:
            Optional[str]: Decoded QR code data, or None if not found
        """
        try:
            if pil_image is None:
                raise ValueError("No image provided")
            
            # Convert PIL image to numpy array
            image_np = np.array(pil_image)
            
            # Decode QR code
            decoded_objects = pyzbar.decode(image_np)
            
            if decoded_objects:
                qr_data = decoded_objects[0].data.decode('utf-8')
                self.last_scan_result = qr_data
                return qr_data
            
            return None
        
        except Exception as e:
            raise Exception(f"Error scanning image: {e}")
    
    def start_webcam_scan(self, callback=None, timeout: int = 0) -> Optional[str]:
        """
        Start scanning from webcam in a separate thread.
        
        Args:
            callback: Function to call with scan results (optional)
            timeout (int): Timeout in seconds (0 = infinite)
        
        Returns:
            Optional[str]: Decoded QR code data when found
        """
        try:
            if self.is_scanning:
                raise RuntimeError("Scanning already in progress")
            
            self.is_scanning = True
            result = [None]  # Use list to modify in nested function
            
            def scan_worker():
                cap = cv2.VideoCapture(0)
                
                if not cap.isOpened():
                    raise RuntimeError("Could not open camera")
                
                try:
                    while self.is_scanning:
                        ret, frame = cap.read()
                        
                        if not ret:
                            break
                        
                        # Decode QR code
                        decoded_objects = pyzbar.decode(frame)
                        
                        if decoded_objects:
                            qr_data = decoded_objects[0].data.decode('utf-8')
                            self.last_scan_result = qr_data
                            result[0] = qr_data
                            
                            if callback:
                                callback(qr_data)
                            
                            self.is_scanning = False
                            break
                
                finally:
                    cap.release()
            
            self.scan_thread = threading.Thread(target=scan_worker, daemon=True)
            self.scan_thread.start()
            
            return result[0]
        
        except Exception as e:
            raise Exception(f"Error starting webcam scan: {e}")
    
    def scan_webcam_direct(self) -> Optional[Tuple[str, Image.Image]]:
        """
        Scan QR code directly from webcam (blocking).
        
        Returns:
            Optional[Tuple[str, Image.Image]]: Tuple of (qr_data, frame_image) or None
        """
        try:
            cap = cv2.VideoCapture(0)
            
            if not cap.isOpened():
                raise RuntimeError("Could not open camera")
            
            try:
                while True:
                    ret, frame = cap.read()
                    
                    if not ret:
                        break
                    
                    # Decode QR code
                    decoded_objects = pyzbar.decode(frame)
                    
                    if decoded_objects:
                        qr_data = decoded_objects[0].data.decode('utf-8')
                        self.last_scan_result = qr_data
                        
                        # Convert frame to PIL Image
                        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                        pil_image = Image.fromarray(frame_rgb)
                        
                        return qr_data, pil_image
            
            finally:
                cap.release()
            
            return None
        
        except Exception as e:
            raise Exception(f"Error scanning from webcam: {e}")
    
    def stop_webcam_scan(self) -> None:
        """Stop the ongoing webcam scan."""
        self.is_scanning = False
        if self.scan_thread and self.scan_thread.is_alive():
            self.scan_thread.join(timeout=2)
    
    def scan_with_visual_feedback(self, draw_boxes: bool = True) -> Optional[Tuple[str, Image.Image]]:
        """
        Scan from webcam with visual feedback (draws boxes around QR codes).
        
        Args:
            draw_boxes (bool): Whether to draw boxes around detected QR codes
        
        Returns:
            Optional[Tuple[str, Image.Image]]: Tuple of (qr_data, annotated_frame)
        """
        try:
            cap = cv2.VideoCapture(0)
            
            if not cap.isOpened():
                raise RuntimeError("Could not open camera")
            
            try:
                while True:
                    ret, frame = cap.read()
                    
                    if not ret:
                        break
                    
                    # Decode QR code
                    decoded_objects = pyzbar.decode(frame)
                    
                    if draw_boxes and decoded_objects:
                        for obj in decoded_objects:
                            points = obj.polygon
                            if len(points) == 4:
                                pts = np.array([(pt.x, pt.y) for pt in points], dtype=np.int32) # type: ignore
                                cv2.polylines(frame, [pts], True, (0, 255, 0), 2)
                    
                    if decoded_objects:
                        qr_data = decoded_objects[0].data.decode('utf-8')
                        self.last_scan_result = qr_data
                        
                        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                        pil_image = Image.fromarray(frame_rgb)
                        
                        return qr_data, pil_image
            
            finally:
                cap.release()
            
            return None
        
        except Exception as e:
            raise Exception(f"Error scanning with visual feedback: {e}")
    
    @staticmethod
    def is_url(data: str) -> bool:
        """Check if scanned data is a URL."""
        return data.startswith(('http://', 'https://', 'www.'))
    
    @staticmethod
    def is_email(data: str) -> bool:
        """Check if scanned data is an email."""
        return data.startswith('mailto:') or ('@' in data and '.' in data)
    
    @staticmethod
    def is_phone(data: str) -> bool:
        """Check if scanned data is a phone number."""
        return data.startswith('tel:') or data.replace('+', '').replace('-', '').replace(' ', '').isdigit()
    
    @staticmethod
    def get_data_type(data: str) -> str:
        """
        Determine the type of scanned data.
        
        Args:
            data (str): Scanned data
        
        Returns:
            str: Data type ('URL', 'Email', 'Phone', 'Text')
        """
        if QRCodeScanner.is_url(data):
            return 'URL'
        elif QRCodeScanner.is_email(data):
            return 'Email'
        elif QRCodeScanner.is_phone(data):
            return 'Phone'
        else:
            return 'Text'
