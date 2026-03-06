"""
Role Switching Policy Engine
Manages role transitions, access control, and validation
"""
from enum import Enum
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RoleType(Enum):
    """Enhanced role types with subtypes"""
    DONOR_INDIVIDUAL = "donor_individual"
    DONOR_RESTAURANT = "donor_restaurant"
    DONOR_NGO = "donor_ngo"
    RECIPIENT_INDIVIDUAL = "recipient_individual"
    RECIPIENT_NGO = "recipient_ngo"
    HOME_USER = "home_user"

    @property
    def base_role(self):
        """Get base role type"""
        if self.value.startswith('donor'):
            return 'donor'
        elif self.value.startswith('recipient'):
            return 'recipient'
        else:
            return 'home_user'

    @property
    def display_name(self):
        """Get user-friendly display name"""
        names = {
            'donor_individual': 'Individual Donor',
            'donor_restaurant': 'Restaurant Donor',
            'donor_ngo': 'NGO Donor',
            'recipient_individual': 'Individual Recipient',
            'recipient_ngo': 'NGO Recipient',
            'home_user': 'Home User'
        }
        return names.get(self.value, self.value.replace('_', ' ').title())

    @property
    def icon(self):
        """Get Bootstrap icon class"""
        icons = {
            'donor_individual': 'bi-person-heart',
            'donor_restaurant': 'bi-shop',
            'donor_ngo': 'bi-building',
            'recipient_individual': 'bi-person-check',
            'recipient_ngo': 'bi-people',
            'home_user': 'bi-house-heart'
        }
        return icons.get(self.value, 'bi-circle')


class TransitionResult(Enum):
    """Result of role transition attempt"""
    ALLOWED = "allowed"
    WARNING = "warning"
    BLOCKED = "blocked"


class RolePolicy:
    """Central role switching policy engine"""
    
    def __init__(self):
        self.role_hierarchy = {
            RoleType.HOME_USER: 0,  # Most flexible
            RoleType.DONOR_INDIVIDUAL: 1,
            RoleType.RECIPIENT_INDIVIDUAL: 1,
            RoleType.DONOR_RESTAURANT: 2,
            RoleType.DONOR_NGO: 3,
            RoleType.RECIPIENT_NGO: 3,  # Requires verification
        }
        
        # Define allowed transitions with warning/blocking rules
        self.transition_matrix = self._build_transition_matrix()
        
        # Rate limiting: max switches per time period
        self.rate_limits = {
            'max_switches_per_hour': 10,
            'max_switches_per_day': 50,
            'cooldown_minutes': 2
        }
    
    def _build_transition_matrix(self) -> Dict:
        """Build transition rules matrix"""
        return {
            # From HOME_USER - most flexible
            RoleType.HOME_USER: {
                RoleType.DONOR_INDIVIDUAL: TransitionResult.ALLOWED,
                RoleType.DONOR_RESTAURANT: TransitionResult.ALLOWED,
                RoleType.DONOR_NGO: TransitionResult.ALLOWED,
                RoleType.RECIPIENT_INDIVIDUAL: TransitionResult.ALLOWED,
                RoleType.RECIPIENT_NGO: TransitionResult.BLOCKED,  # Requires verification
            },
            
            # From DONOR_INDIVIDUAL
            RoleType.DONOR_INDIVIDUAL: {
                RoleType.HOME_USER: TransitionResult.ALLOWED,
                RoleType.DONOR_RESTAURANT: TransitionResult.WARNING,  # Different business context
                RoleType.DONOR_NGO: TransitionResult.WARNING,
                RoleType.RECIPIENT_INDIVIDUAL: TransitionResult.ALLOWED,
                RoleType.RECIPIENT_NGO: TransitionResult.BLOCKED,
            },
            
            # From DONOR_RESTAURANT  
            RoleType.DONOR_RESTAURANT: {
                RoleType.HOME_USER: TransitionResult.ALLOWED,
                RoleType.DONOR_INDIVIDUAL: TransitionResult.WARNING,
                RoleType.DONOR_NGO: TransitionResult.WARNING,
                RoleType.RECIPIENT_INDIVIDUAL: TransitionResult.WARNING,  # Conflict of interest
                RoleType.RECIPIENT_NGO: TransitionResult.BLOCKED,  # Major conflict
            },
            
            # From DONOR_NGO
            RoleType.DONOR_NGO: {
                RoleType.HOME_USER: TransitionResult.ALLOWED,
                RoleType.DONOR_INDIVIDUAL: TransitionResult.WARNING,
                RoleType.DONOR_RESTAURANT: TransitionResult.WARNING,
                RoleType.RECIPIENT_INDIVIDUAL: TransitionResult.WARNING,
                RoleType.RECIPIENT_NGO: TransitionResult.BLOCKED,  # Major conflict
            },
            
            # From RECIPIENT_INDIVIDUAL
            RoleType.RECIPIENT_INDIVIDUAL: {
                RoleType.HOME_USER: TransitionResult.ALLOWED,
                RoleType.DONOR_INDIVIDUAL: TransitionResult.ALLOWED,
                RoleType.DONOR_RESTAURANT: TransitionResult.WARNING,
                RoleType.DONOR_NGO: TransitionResult.WARNING,
                RoleType.RECIPIENT_NGO: TransitionResult.BLOCKED,
            },
            
            # From RECIPIENT_NGO - most restricted
            RoleType.RECIPIENT_NGO: {
                RoleType.HOME_USER: TransitionResult.ALLOWED,
                RoleType.DONOR_INDIVIDUAL: TransitionResult.WARNING,
                RoleType.DONOR_RESTAURANT: TransitionResult.BLOCKED,
                RoleType.DONOR_NGO: TransitionResult.BLOCKED,
                RoleType.RECIPIENT_INDIVIDUAL: TransitionResult.WARNING,
            }
        }
    
    def check_transition(self, from_role: str, to_role: str, user_verification_status: bool = False, 
                        switch_history: List[Dict] = None) -> Tuple[TransitionResult, str]:
        """
        Check if role transition is allowed
        
        Args:
            from_role: Current user role
            to_role: Desired role
            user_verification_status: Whether user is verified for NGO roles
            switch_history: Recent switching history for rate limiting
            
        Returns:
            Tuple of (TransitionResult, message)
        """
        try:
            # Convert string roles to enum
            from_role_enum = self._normalize_role(from_role)
            to_role_enum = self._normalize_role(to_role)
            
            # Same role - allowed
            if from_role_enum == to_role_enum:
                return TransitionResult.ALLOWED, "No change required"
            
            # Check NGO verification requirement
            if to_role_enum == RoleType.RECIPIENT_NGO and not user_verification_status:
                return TransitionResult.BLOCKED, "NGO Recipient role requires verification. Please complete the verification process first."
            
            # Check rate limiting
            if switch_history:
                rate_limit_result = self._check_rate_limits(switch_history)
                if rate_limit_result[0] == TransitionResult.BLOCKED:
                    return rate_limit_result
            
            # Check transition matrix
            if from_role_enum in self.transition_matrix:
                transition_rules = self.transition_matrix[from_role_enum]
                if to_role_enum in transition_rules:
                    result = transition_rules[to_role_enum]
                    message = self._get_transition_message(from_role_enum, to_role_enum, result)
                    return result, message
            
            # Default to warning for undefined transitions
            return TransitionResult.WARNING, f"Switching from {from_role_enum.display_name} to {to_role_enum.display_name} may have unexpected effects. Proceed with caution."
            
        except Exception as e:
            logger.error(f"Error checking role transition: {e}")
            return TransitionResult.BLOCKED, "Unable to verify role transition. Please try again."
    
    def _normalize_role(self, role: str) -> RoleType:
        """Convert string role to RoleType enum"""
        # Handle legacy role formats
        role_mapping = {
            'donor': RoleType.DONOR_INDIVIDUAL,
            'recipient': RoleType.RECIPIENT_INDIVIDUAL,
            'home_user': RoleType.HOME_USER
        }
        
        if role in role_mapping:
            return role_mapping[role]
        
        # Try direct enum lookup
        for role_type in RoleType:
            if role_type.value == role:
                return role_type
        
        # Default fallback
        return RoleType.HOME_USER
    
    def _check_rate_limits(self, switch_history: List[Dict]) -> Tuple[TransitionResult, str]:
        """Check if user is within rate limits"""
        now = datetime.utcnow()
        
        # Rate limiting disabled for smoother UX; return warning instead of blocking
        try:
            hour_ago = now - timedelta(hours=1)
            recent_switches = [s for s in switch_history if s.get('timestamp')]
            # If extremely high frequency, show warning but allow
            if len(recent_switches) >= self.rate_limits['max_switches_per_hour']:
                return TransitionResult.WARNING, f"You are switching roles frequently. Please slow down to avoid confusion."
        except Exception:
            pass
        return TransitionResult.ALLOWED, "Rate limit check passed"
    
    def _get_transition_message(self, from_role: RoleType, to_role: RoleType, result: TransitionResult) -> str:
        """Generate appropriate message for transition"""
        messages = {
            TransitionResult.ALLOWED: f"Successfully switched from {from_role.display_name} to {to_role.display_name}",
            TransitionResult.WARNING: self._get_warning_message(from_role, to_role),
            TransitionResult.BLOCKED: self._get_blocked_message(from_role, to_role)
        }
        return messages.get(result, "Role transition processed")
    
    def _get_warning_message(self, from_role: RoleType, to_role: RoleType) -> str:
        """Generate warning message for specific transition"""
        if from_role.value.startswith('donor') and to_role.value.startswith('recipient'):
            return f"⚠️ Switching from {from_role.display_name} to {to_role.display_name} may create conflicts of interest. You'll see donations from a different perspective."
        elif from_role == RoleType.DONOR_RESTAURANT and to_role == RoleType.RECIPIENT_INDIVIDUAL:
            return f"⚠️ Restaurant donors typically don't become individual recipients. This may affect your credibility in the system."
        else:
            return f"⚠️ Switching from {from_role.display_name} to {to_role.display_name} - please ensure this matches your current situation."
    
    def _get_blocked_message(self, from_role: RoleType, to_role: RoleType) -> str:
        """Generate blocked message for specific transition"""
        if to_role == RoleType.RECIPIENT_NGO:
            return "🚫 NGO Recipient role requires verification to prevent misuse. Please complete the verification process first."
        elif from_role.value.startswith('donor') and to_role == RoleType.RECIPIENT_NGO:
            return "🚫 Direct transition from donor to NGO recipient is not permitted to maintain system integrity."
        else:
            return f"🚫 Transition from {from_role.display_name} to {to_role.display_name} is not permitted."
    
    def get_available_roles(self, current_role: str, user_verification_status: bool = False) -> List[Dict]:
        """Get list of available roles for transition with their status"""
        available_roles = []
        current_role_enum = self._normalize_role(current_role)
        
        for role_type in RoleType:
            if role_type == current_role_enum:
                continue
                
            result, message = self.check_transition(current_role, role_type.value, user_verification_status)
            
            available_roles.append({
                'role': role_type.value,
                'display_name': role_type.display_name,
                'icon': role_type.icon,
                'status': result.value,
                'message': message,
                'enabled': result != TransitionResult.BLOCKED
            })
        
        return available_roles


# Global policy instance
role_policy = RolePolicy()