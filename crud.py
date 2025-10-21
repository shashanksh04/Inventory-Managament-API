from sqlalchemy.orm import Session
from models import Product
from schemas import ProductCreate, ProductUpdate
from typing import List, Optional

def get_product(db: Session, product_id: int) -> Optional[Product]:
    """Get a single product by ID."""
    return db.query(Product).filter(Product.id == product_id).first()

def get_product_by_sku(db: Session, sku: str) -> Optional[Product]:
    """Get a product by SKU."""
    return db.query(Product).filter(Product.sku == sku).first()

def get_products(db: Session, skip: int = 0, limit: int = 100, category: Optional[str] = None) -> List[Product]:
    """Get all products with optional filtering."""
    query = db.query(Product)
    if category:
        query = query.filter(Product.category == category)
    
    return query.offset(skip).limit(limit).all()

def create_product(db: Session, product: ProductCreate) -> Product:
    """Create a new product."""
    db_product = Product(**product.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product

def update_product(
    db: Session, 
    product_id: int, 
    product_update: ProductUpdate
) -> Optional[Product]:
    """Update a product."""
    db_product = db.query(Product).filter(Product.id == product_id).first()
    
    if not db_product:
        return None
    
    # Update only provided fields
    update_data = product_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_product, field, value)
    
    db.commit()
    db.refresh(db_product)
    return db_product

def delete_product(db: Session, product_id: int) -> bool:
    """Delete a product."""
    db_product = db.query(Product).filter(Product.id == product_id).first()
    
    if not db_product:
        return False
    
    db.delete(db_product)
    db.commit()
    return True

def search_products(db: Session, search_term: str) -> List[Product]:
    """Search products by name or SKU."""
    search_pattern = f"%{search_term}%"
    return db.query(Product).filter(
        (Product.name.like(search_pattern)) | 
        (Product.sku.like(search_pattern))
    ).all()
