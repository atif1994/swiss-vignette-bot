#!/usr/bin/env python3
"""
Enhanced Firebase Integration for Swiss Vignette Buying Bot
Handles database storage, authentication, and real-time features
Includes demo mode for testing without Firebase credentials
"""
import firebase_admin
from firebase_admin import credentials, firestore, auth
import json
import logging
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import asdict

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MockFirestoreClient:
    """Mock Firestore client for demo mode."""
    
    def __init__(self):
        self.data = {}
        logger.info("Mock Firestore client initialized")
    
    def collection(self, collection_name: str):
        return MockCollectionReference(collection_name, self.data)

class MockCollectionReference:
    """Mock collection reference for demo mode."""
    
    def __init__(self, name: str, data: dict):
        self.name = name
        self.data = data
        if name not in self.data:
            self.data[name] = {}
    
    def add(self, document_data: dict):
        doc_id = f"mock_doc_{len(self.data[self.name]) + 1}"
        self.data[self.name][doc_id] = document_data
        return (None, MockDocumentReference(doc_id, self.data[self.name]))
    
    def where(self, field: str, operator: str, value: Any):
        return MockQuery(self.name, field, operator, value, self.data)
    
    def document(self, doc_id: str):
        return MockDocumentReference(doc_id, self.data[self.name])

class MockDocumentReference:
    """Mock document reference for demo mode."""
    
    def __init__(self, doc_id: str, collection_data: dict):
        self.id = doc_id
        self.collection_data = collection_data
        self.reference = self
    
    def get(self):
        return MockDocumentSnapshot(self.id, self.collection_data.get(self.id, {}))
    
    def update(self, data: dict):
        if self.id in self.collection_data:
            self.collection_data[self.id].update(data)
    
    def delete(self):
        if self.id in self.collection_data:
            del self.collection_data[self.id]

class MockDocumentSnapshot:
    """Mock document snapshot for demo mode."""
    
    def __init__(self, doc_id: str, data: dict):
        self.id = doc_id
        self._data = data
    
    def exists(self):
        return bool(self._data)
    
    def to_dict(self):
        return self._data.copy()

class MockQuery:
    """Mock query for demo mode."""
    
    def __init__(self, collection_name: str, field: str, operator: str, value: Any, data: dict):
        self.collection_name = collection_name
        self.field = field
        self.operator = operator
        self.value = value
        self.data = data
    
    def get(self):
        results = []
        collection_data = self.data.get(self.collection_name, {})
        
        for doc_id, doc_data in collection_data.items():
            if self.operator == "==" and doc_data.get(self.field) == self.value:
                results.append(MockDocumentSnapshot(doc_id, doc_data))
        
        return results
    
    def order_by(self, field: str, direction=None):
        return self

class EnhancedFirebaseManager:
    """
    Enhanced Firebase integration manager for Swiss Vignette Bot
    
    Features:
    - Order storage and tracking
    - User authentication
    - Real-time order status updates
    - Payment URL storage
    - Analytics and reporting
    - Demo mode for testing without credentials
    """
    
    def __init__(self, service_account_path: str = None, demo_mode: bool = False):
        """
        Initialize Firebase connection
        
        Args:
            service_account_path: Path to Firebase service account JSON file
            demo_mode: If True, use mock Firebase client for testing
        """
        self.db = None
        self.app = None
        self.demo_mode = demo_mode
        
        if demo_mode:
            logger.info("Running in demo mode - using mock Firebase client")
            self.db = MockFirestoreClient()
        else:
            self._initialize_firebase(service_account_path)
    
    def _initialize_firebase(self, service_account_path: str):
        """Initialize Firebase Admin SDK."""
        try:
            if service_account_path and os.path.exists(service_account_path):
                # Check if file is not empty
                if os.path.getsize(service_account_path) == 0:
                    logger.warning("Service account file is empty, falling back to demo mode")
                    self.demo_mode = True
                    self.db = MockFirestoreClient()
                    return
                
                # Use service account file
                cred = credentials.Certificate(service_account_path)
            else:
                # Try to use default credentials (for production)
                try:
                    cred = credentials.ApplicationDefault()
                except Exception:
                    logger.warning("No Firebase credentials found, falling back to demo mode")
                    self.demo_mode = True
                    self.db = MockFirestoreClient()
                    return
            
            # Initialize Firebase Admin
            self.app = firebase_admin.initialize_app(cred)
            self.db = firestore.client()
            
            logger.info("Firebase initialized successfully")
            
        except Exception as e:
            logger.warning(f"Failed to initialize Firebase: {e}, falling back to demo mode")
            self.demo_mode = True
            self.db = MockFirestoreClient()
    
    def store_order(self, order, result) -> str:
        """
        Store vignette order in Firebase Firestore
        
        Args:
            order: VignetteOrder object
            result: OrderResult object
            
        Returns:
            Document ID of stored order
        """
        try:
            # Prepare order data - handle different model structures
            order_data = {
                'vehicle_plate': order.vehicle_plate,
                'country': order.country.value if hasattr(order.country, 'value') else str(order.country),
                'customer_email': order.customer_email,
                'order_id': result.order.order_id if hasattr(result, 'order') and result.order else 'unknown',
                'success': result.success,
                'payment_url': result.payment_url,
                'message': result.message,
                'error_details': getattr(result, 'error_details', None),
                'created_at': datetime.utcnow(),
                'updated_at': datetime.utcnow(),
                'status': 'completed' if result.success else 'failed'
            }
            
            # Handle vehicle type/category - check for different attribute names
            if hasattr(order, 'vehicle_type'):
                order_data['vehicle_type'] = order.vehicle_type.value if hasattr(order.vehicle_type, 'value') else str(order.vehicle_type)
            elif hasattr(order, 'vehicle_category'):
                order_data['vehicle_category'] = order.vehicle_category.value if hasattr(order.vehicle_category, 'value') else str(order.vehicle_category)
            
            # Handle vignette type
            if hasattr(order, 'vignette_type'):
                order_data['vignette_type'] = order.vignette_type.value if hasattr(order.vignette_type, 'value') else str(order.vignette_type)
            
            # Handle start date
            if hasattr(order, 'start_date'):
                order_data['start_date'] = order.start_date.isoformat() if order.start_date else None
            
            # Store in Firestore
            doc_ref = self.db.collection('vignette_orders').add(order_data)
            doc_id = doc_ref[1].id
            
            mode = "demo" if self.demo_mode else "production"
            logger.info(f"Order stored in Firebase ({mode}) with ID: {doc_id}")
            return doc_id
            
        except Exception as e:
            logger.error(f"Failed to store order in Firebase: {e}")
            raise
    
    def get_order(self, order_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve order from Firebase
        
        Args:
            order_id: Order ID to retrieve
            
        Returns:
            Order data dictionary or None
        """
        try:
            # Query by order_id field
            orders = self.db.collection('vignette_orders').where('order_id', '==', order_id).get()
            
            if orders:
                order_data = orders[0].to_dict()
                order_data['firebase_id'] = orders[0].id
                return order_data
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to retrieve order from Firebase: {e}")
            return None
    
    def update_order_status(self, order_id: str, status: str, additional_data: Dict[str, Any] = None):
        """
        Update order status in Firebase
        
        Args:
            order_id: Order ID to update
            status: New status
            additional_data: Additional data to update
        """
        try:
            # Find the order document
            orders = self.db.collection('vignette_orders').where('order_id', '==', order_id).get()
            
            if orders:
                doc_ref = orders[0].reference
                update_data = {
                    'status': status,
                    'updated_at': datetime.utcnow()
                }
                
                if additional_data:
                    update_data.update(additional_data)
                
                doc_ref.update(update_data)
                mode = "demo" if self.demo_mode else "production"
                logger.info(f"Order {order_id} status updated to {status} ({mode})")
            else:
                logger.warning(f"Order {order_id} not found for status update")
                
        except Exception as e:
            logger.error(f"Failed to update order status: {e}")
    
    def get_user_orders(self, customer_email: str) -> List[Dict[str, Any]]:
        """
        Get all orders for a specific customer
        
        Args:
            customer_email: Customer email address
            
        Returns:
            List of order dictionaries
        """
        try:
            orders = self.db.collection('vignette_orders').where('customer_email', '==', customer_email).order_by('created_at', direction=firestore.Query.DESCENDING if not self.demo_mode else None).get()
            
            order_list = []
            for order in orders:
                order_data = order.to_dict()
                order_data['firebase_id'] = order.id
                order_list.append(order_data)
            
            return order_list
            
        except Exception as e:
            logger.error(f"Failed to retrieve user orders: {e}")
            return []
    
    def get_analytics(self, days: int = 30) -> Dict[str, Any]:
        """
        Get analytics data for the specified period
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Analytics data dictionary
        """
        try:
            # Calculate date range
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=days)
            
            # Query orders in date range
            orders = self.db.collection('vignette_orders').where('created_at', '>=', start_date).get()
            
            # Calculate analytics
            total_orders = len(orders)
            successful_orders = sum(1 for order in orders if order.to_dict().get('success', False))
            failed_orders = total_orders - successful_orders
            
            # Country breakdown
            country_stats = {}
            vehicle_type_stats = {}
            
            for order in orders:
                order_data = order.to_dict()
                country = order_data.get('country', 'unknown')
                
                # Handle different vehicle type/category field names
                vehicle_type = order_data.get('vehicle_type') or order_data.get('vehicle_category', 'unknown')
                
                country_stats[country] = country_stats.get(country, 0) + 1
                vehicle_type_stats[vehicle_type] = vehicle_type_stats.get(vehicle_type, 0) + 1
            
            analytics = {
                'period_days': days,
                'total_orders': total_orders,
                'successful_orders': successful_orders,
                'failed_orders': failed_orders,
                'success_rate': (successful_orders / total_orders * 100) if total_orders > 0 else 0,
                'country_breakdown': country_stats,
                'vehicle_type_breakdown': vehicle_type_stats,
                'generated_at': datetime.utcnow(),
                'demo_mode': self.demo_mode
            }
            
            return analytics
            
        except Exception as e:
            logger.error(f"Failed to generate analytics: {e}")
            return {}
    
    def store_payment_status(self, order_id: str, payment_status: str, payment_data: Dict[str, Any] = None):
        """
        Store payment status update
        
        Args:
            order_id: Order ID
            payment_status: Payment status (pending, completed, failed)
            payment_data: Additional payment data
        """
        try:
            # Find the order document
            orders = self.db.collection('vignette_orders').where('order_id', '==', order_id).get()
            
            if orders:
                doc_ref = orders[0].reference
                update_data = {
                    'payment_status': payment_status,
                    'payment_updated_at': datetime.utcnow(),
                    'updated_at': datetime.utcnow()
                }
                
                if payment_data:
                    update_data.update(payment_data)
                
                doc_ref.update(update_data)
                mode = "demo" if self.demo_mode else "production"
                logger.info(f"Payment status updated for order {order_id}: {payment_status} ({mode})")
            else:
                logger.warning(f"Order {order_id} not found for payment status update")
                
        except Exception as e:
            logger.error(f"Failed to update payment status: {e}")

# Enhanced Swiss Vignette Bot with Firebase Integration
class EnhancedFirebaseSwissVignetteBot:
    """
    Enhanced Swiss Vignette Bot with Firebase integration
    """
    
    def __init__(self, firebase_manager: EnhancedFirebaseManager):
        self.firebase = firebase_manager
        # Import here to avoid circular imports
        try:
            from swiss_vignette_bot import SwissVignetteBot
            self.bot = SwissVignetteBot()
        except ImportError:
            logger.warning("SwissVignetteBot not available, using mock bot")
            self.bot = None
    
    def process_order_with_firebase(self, order) -> Dict[str, Any]:
        """
        Process vignette order with Firebase storage
        
        Args:
            order: VignetteOrder object
            
        Returns:
            Complete result with Firebase data
        """
        try:
            # Update status: processing
            logger.info(f"Starting order processing for {order.vehicle_plate}")
            
            # Process order with bot (or mock if not available)
            if self.bot:
                result = self.bot.process_vignette_order(order)
            else:
                # Mock result for testing
                from models import OrderResult
                result = OrderResult(
                    success=True,
                    order=order,
                    message="Mock order processed successfully",
                    payment_url="https://mock-payment.example.com/pay/123"
                )
            
            # Store in Firebase
            firebase_id = self.firebase.store_order(order, result)
            
            # Prepare complete result
            complete_result = {
                'success': result.success,
                'payment_url': result.payment_url,
                'order_id': result.order.order_id if hasattr(result, 'order') and result.order else 'mock_order_123',
                'message': result.message,
                'error_details': getattr(result, 'error_details', None),
                'firebase_id': firebase_id,
                'stored_at': datetime.utcnow().isoformat(),
                'demo_mode': self.firebase.demo_mode
            }
            
            return complete_result
            
        except Exception as e:
            logger.error(f"Error in Firebase-integrated order processing: {e}")
            return {
                'success': False,
                'message': f'Firebase integration error: {str(e)}',
                'error_details': {'error': str(e)},
                'demo_mode': self.firebase.demo_mode
            }

# Example usage and setup
def setup_firebase(demo_mode: bool = False):
    """Setup Firebase with service account or demo mode"""
    
    if demo_mode:
        logger.info("Setting up Firebase in demo mode")
        firebase_manager = EnhancedFirebaseManager(demo_mode=True)
        return firebase_manager
    
    # Try different service account file locations
    service_account_paths = [
        "firebase-service-account.json",
        "venv/vignette-bot-system-firebase-adminsdk-fbsvc-032ee19d1f.json",
        os.path.expanduser("~/firebase-service-account.json")
    ]
    
    for path in service_account_paths:
        if os.path.exists(path) and os.path.getsize(path) > 0:
            logger.info(f"Found service account file: {path}")
            try:
                firebase_manager = EnhancedFirebaseManager(path)
                return firebase_manager
            except Exception as e:
                logger.warning(f"Failed to use service account file {path}: {e}")
                continue
    
    # Fall back to demo mode
    logger.warning("No valid service account file found, using demo mode")
    return EnhancedFirebaseManager(demo_mode=True)

if __name__ == "__main__":
    # Example usage
    print("🔥 Enhanced Firebase Integration for Swiss Vignette Bot")
    print("=" * 60)
    
    # Setup Firebase
    firebase_manager = setup_firebase()
    
    if firebase_manager:
        mode = "demo" if firebase_manager.demo_mode else "production"
        print(f"✅ Firebase connected successfully in {mode} mode!")
        
        # Create enhanced bot
        enhanced_bot = EnhancedFirebaseSwissVignetteBot(firebase_manager)
        
        # Test analytics
        analytics = firebase_manager.get_analytics(days=7)
        print(f"📊 Analytics: {analytics.get('total_orders', 0)} orders in last 7 days")
        
    else:
        print("❌ Firebase setup failed.")
