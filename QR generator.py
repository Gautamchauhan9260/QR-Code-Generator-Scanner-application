"""
QR Code Generator Module for QR Master
Handles QR code generation from various data types.
"""

import qrcode # type: ignore
from qrcode.image.styles.moduledrawers import RoundedModuleDrawer, CircleModuleDrawer # type: ignore
from PIL import Image # type: ignore
from typing import Optional, Tuple
import os


class QRCodeGenerator:
    """Generates QR codes from text, URLs, phone numbers, emails, etc."""
    
    # QR Code generation parameters
    VERSION_MIN = 1  # Smallest QR code version
    VERSION_MAX = 40  # Largest QR code version
    ERROR_CORRECTION = qrcode.constants.ERROR_CORRECT_H  # type: ignore # Highest error correction level
    BOX_SIZE = 10
    BORDER = 4
    
    def __init__(self):
        """Initialize QR Code Generator."""
        self.last_qr_image = None
    
    def generate_qr(self, data: str, size: int = 10, border: int = 4) -> Optional[Image.Image]:
        """
        Generate a QR code from the given data.
        
        Args:
            data (str): The data to encode (text, URL, phone, email, etc.)
            size (int): Size of each box in pixels
            border (int): Border size in boxes
        
        Returns:
            Optional[Image.Image]: PIL Image object of the QR code, or None if failed
        """
        try:
            if not data or not isinstance(data, str):
                raise ValueError("Data must be a non-empty string")
            
            # Create QR code instance
            qr = qrcode.QRCode(
                version=None,  # Auto-detect version
                error_correction=self.ERROR_CORRECTION,
                box_size=size,
                border=border,
            )
            
            # Add data and generate
            qr.add_data(data)
            qr.make(fit=True)
            
            # Create image with black and white
            img = qr.make_image(fill_color="black", back_color="white")
            
            # Store for preview
            self.last_qr_image = img
            
            return img # type: ignore
        
        except Exception as e:
            raise Exception(f"Error generating QR code: {e}")
    
    def generate_qr_styled(self, data: str, style: str = "square", 
                          size: int = 10, border: int = 4) -> Optional[Image.Image]:
        """
        Generate a styled QR code.
        
        Args:
            data (str): The data to encode
            style (str): Style type ('square', 'rounded', 'circle')
            size (int): Size of each box in pixels
            border (int): Border size in boxes
        
        Returns:
            Optional[Image.Image]: PIL Image object of the styled QR code
        """
        try:
            if not data or not isinstance(data, str):
                raise ValueError("Data must be a non-empty string")
            
            qr = qrcode.QRCode(
                version=None,
                error_correction=self.ERROR_CORRECTION,
                box_size=size,
                border=border,
            )
            
            qr.add_data(data)
            qr.make(fit=True)
            
            # Apply style based on user choice
            if style == "rounded":
                img = qr.make_image(
                    fill_color="black",
                    back_color="white",
                    module_drawer=RoundedModuleDrawer()
                )
            elif style == "circle":
                img = qr.make_image(
                    fill_color="black",
                    back_color="white",
                    module_drawer=CircleModuleDrawer()
                )
            else:  # square (default)
                img = qr.make_image(fill_color="black", back_color="white")
            
            self.last_qr_image = img
            return img # type: ignore
        
        except Exception as e:
            raise Exception(f"Error generating styled QR code: {e}")
    
    def save_qr_code(self, image: Image.Image, file_path: str) -> bool:
        """
        Save QR code image to file.
        
        Args:
            image (Image.Image): PIL Image object
            file_path (str): Path where to save the image
        
        Returns:
            bool: True if successful
        """
        try:
            if not image:
                raise ValueError("No image to save")
            
            if not file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp')):
                file_path += '.png'
            
            # Ensure directory exists
            directory = os.path.dirname(file_path)
            if directory and not os.path.exists(directory):
                os.makedirs(directory)
            
            # Save image
            image.save(file_path, 'PNG')
            
            return True
        
        except Exception as e:
            raise Exception(f"Error saving QR code: {e}")
    
    def get_qr_size_info(self, data: str) -> dict:
        """
        Get information about QR code size needed for given data.
        
        Args:
            data (str): The data to encode
        
        Returns:
            dict: Dictionary with version, module_count, and estimated_size
        """
        try:
            qr = qrcode.QRCode(
                version=None,
                error_correction=self.ERROR_CORRECTION,
                box_size=1,
                border=self.BORDER,
            )
            
            qr.add_data(data)
            qr.make(fit=True)
            
            module_count = len(qr.modules)
            
            return {
                'version': qr.version,
                'module_count': module_count,
                'modules_per_side': module_count,
                'estimated_size': f"{module_count}x{module_count}",
                'data_length': len(data)
            }
        
        except Exception as e:
            raise Exception(f"Error getting QR size info: {e}")
    
    @staticmethod
    def validate_url(url: str) -> bool:
        """
        Validate if input is a valid URL.
        
        Args:
            url (str): URL to validate
        
        Returns:
            bool: True if valid URL
        """
        return url.startswith(('http://', 'https://', 'www.'))
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """
        Validate if input is a valid email.
        
        Args:
            email (str): Email to validate
        
        Returns:
            bool: True if valid email format
        """
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @staticmethod
    def validate_phone(phone: str) -> bool:
        """
        Validate if input is a valid phone number.
        
        Args:
            phone (str): Phone number to validate
        
        Returns:
            bool: True if valid phone format
        """
        import re
        # Accept various phone formats
        pattern = r'^[\+]?[(]?[0-9]{3}[)]?[-\s\.]?[0-9]{3}[-\s\.]?[0-9]{4,6}$'
        return bool(re.match(pattern, phone.replace(' ', '')))
    
    @staticmethod
    def format_phone(phone: str) -> str:
        """
        Format phone number for QR code.
        
        Args:
            phone (str): Raw phone number
        
        Returns:
            str: Formatted phone number with tel: prefix
        """
        # Remove common separators
        cleaned = ''.join(c for c in phone if c.isdigit() or c == '+')
        return f"tel:{cleaned}"
    
    @staticmethod
    def format_email(email: str) -> str:
        """
        Format email for QR code.
        
        Args:
            email (str): Email address
        
        Returns:
            str: Formatted email with mailto: prefix
        """
        return f"mailto:{email.strip()}"