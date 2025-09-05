"""
CTP Authentication Validator
Helps validate and troubleshoot CTP authentication issues
"""

class CTPValidator:
    """CTP configuration validator and troubleshooter"""
    
    @staticmethod
    def suggest_solutions(error_msg: str):
        """Suggest solutions based on error message"""
        suggestions = []
        
        error_lower = error_msg.lower()
        
        if "客户端认证失败" in error_msg or "authentication failed" in error_lower:
            suggestions.extend([
                "1. Verify BrokerID with your broker (check account details)",
                "2. Confirm AppID is registered and authorized", 
                "3. Check if AuthCode has expired - request new one",
                "4. Ensure IP address is whitelisted by broker",
                "5. Contact broker support for account verification"
            ])
            
        if "network" in error_lower or "connection" in error_lower:
            suggestions.extend([
                "6. Check network connectivity to CTP server",
                "7. Verify firewall allows CTP connections", 
                "8. Try alternative server if available"
            ])
            
        return suggestions