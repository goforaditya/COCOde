"""Code formatters for Python and JavaScript."""
import black
import jsbeautifier
from typing import Tuple


class CodeFormatter:
    """Format code using black (Python) and jsbeautifier (JS)."""
    
    @staticmethod
    def format_python(code: str) -> Tuple[str, str]:
        """
        Format Python code using black.
        
        Args:
            code: Python code string
            
        Returns:
            Tuple of (formatted_code, error_message)
        """
        try:
            formatted = black.format_str(code, mode=black.FileMode())
            return formatted, ""
        except Exception as e:
            return code, f"Error formatting Python code: {str(e)}"
    
    @staticmethod
    def format_javascript(code: str) -> Tuple[str, str]:
        """
        Format JavaScript code using jsbeautifier.
        
        Args:
            code: JavaScript code string
            
        Returns:
            Tuple of (formatted_code, error_message)
        """
        try:
            opts = jsbeautifier.default_options()
            opts.indent_size = 2
            formatted = jsbeautifier.beautify(code, opts)
            return formatted, ""
        except Exception as e:
            return code, f"Error formatting JavaScript code: {str(e)}"
    
    @staticmethod
    def format_code(code: str, language: str) -> Tuple[str, str]:
        """
        Format code based on language.
        
        Args:
            code: Code string
            language: Language (python, javascript, js)
            
        Returns:
            Tuple of (formatted_code, error_message)
        """
        language = language.lower()
        
        if language in ['python', 'py']:
            return CodeFormatter.format_python(code)
        elif language in ['javascript', 'js']:
            return CodeFormatter.format_javascript(code)
        else:
            return code, f"Unsupported language: {language}"


# Global formatter instance
code_formatter = CodeFormatter()
