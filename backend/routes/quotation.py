from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from database import db
from models import Quotation, QuotationItem, CompanySettings
from datetime import datetime

quotation_bp = Blueprint('quotation', __name__)

def require_admin():
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    return None

def calculate_totals(items_data, paye_percentage=5.0):
    """Calculate subtotal, PAYE, and total amounts"""
    subtotal = 0
    for item_data in items_data:
        quantity = float(item_data['quantity'])
        unit_price = float(item_data['unit_price'])
        subtotal += quantity * unit_price

    paye_amount = subtotal * (paye_percentage / 100)
    total_amount = subtotal - paye_amount

    return subtotal, paye_amount, total_amount

@quotation_bp.route('/', methods=['POST'])
@login_required
def create_quotation():
    error = require_admin()
    if error:
        return error

    try:
        data = request.get_json()

        # Validation
        required_fields = ['quotation_number', 'client_name', 'quotation_date', 'items']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400

        # Check if quotation number already exists
        existing_quotation = Quotation.query.filter_by(quotation_number=data['quotation_number']).first()
        if existing_quotation:
            return jsonify({'error': 'Quotation number already exists'}), 400

        # Parse dates
        quotation_date = datetime.strptime(data['quotation_date'], '%Y-%m-%d').date()
        valid_until = None
        if data.get('valid_until'):
            valid_until = datetime.strptime(data['valid_until'], '%Y-%m-%d').date()

        # Get PAYE percentage (from data or default)
        paye_percentage = float(data.get('paye_percentage', 5.0))

        # Calculate totals
        subtotal, paye_amount, total_amount = calculate_totals(data['items'], paye_percentage)

        # Create quotation
        quotation = Quotation(
            quotation_number=data['quotation_number'],
            client_name=data['client_name'].strip(),
            client_address=data.get('client_address', '').strip(),
            quotation_date=quotation_date,
            valid_until=valid_until,
            subtotal=subtotal,
            paye_percentage=paye_percentage,
            paye_amount=paye_amount,
            total_amount=total_amount,
            notes=data.get('notes', '').strip(),
            status=data.get('status', 'draft'),
            created_by=current_user.id
        )

        db.session.add(quotation)
        db.session.flush()  # Get the quotation ID

        # Add quotation items
        for item_data in data['items']:
            if not all(k in item_data for k in ['description', 'quantity', 'unit_price']):
                return jsonify({'error': 'Each item must have description, quantity, and unit_price'}), 400

            quantity = float(item_data['quantity'])
            unit_price = float(item_data['unit_price'])
            total_price = quantity * unit_price

            item = QuotationItem(
                quotation_id=quotation.id,
                description=item_data['description'].strip(),
                quantity=quantity,
                unit_price=unit_price,
                total_price=total_price
            )
            db.session.add(item)

        db.session.commit()

        return jsonify({
            'message': 'Quotation created successfully',
            'quotation': {
                'id': quotation.id,
                'quotation_number': quotation.quotation_number,
                'subtotal': quotation.subtotal,
                'paye_amount': quotation.paye_amount,
                'total_amount': quotation.total_amount
            }
        }), 201

    except ValueError as e:
        return jsonify({'error': 'Invalid date format or numeric value'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@quotation_bp.route('/', methods=['GET'])
@login_required
def get_all_quotations():
    error = require_admin()
    if error:
        return error

    try:
        search = request.args.get('search', '').strip()
        status_filter = request.args.get('status')

        query = Quotation.query

        if search:
            query = query.filter(
                db.or_(
                    Quotation.quotation_number.contains(search),
                    Quotation.client_name.contains(search)
                )
            )

        if status_filter:
            query = query.filter_by(status=status_filter)

        quotations = query.order_by(Quotation.created_at.desc()).all()

        quotations_data = []
        for quotation in quotations:
            creator_name = quotation.creator.profile.full_name if quotation.creator.profile else quotation.creator.email

            quotations_data.append({
                'id': quotation.id,
                'quotation_number': quotation.quotation_number,
                'client_name': quotation.client_name,
                'quotation_date': quotation.quotation_date.isoformat(),
                'valid_until': quotation.valid_until.isoformat() if quotation.valid_until else None,
                'subtotal': quotation.subtotal,
                'paye_percentage': quotation.paye_percentage,
                'paye_amount': quotation.paye_amount,
                'total_amount': quotation.total_amount,
                'status': quotation.status,
                'created_by': creator_name,
                'created_at': quotation.created_at.isoformat()
            })

        return jsonify({'quotations': quotations_data}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@quotation_bp.route('/<int:quotation_id>', methods=['GET'])
@login_required
def get_quotation_detail(quotation_id):
    error = require_admin()
    if error:
        return error

    try:
        quotation = Quotation.query.get(quotation_id)

        if not quotation:
            return jsonify({'error': 'Quotation not found'}), 404

        # Get quotation items
        items_data = []
        for item in quotation.items:
            items_data.append({
                'id': item.id,
                'description': item.description,
                'quantity': item.quantity,
                'unit_price': item.unit_price,
                'total_price': item.total_price
            })

        creator_name = quotation.creator.profile.full_name if quotation.creator.profile else quotation.creator.email

        return jsonify({
            'quotation': {
                'id': quotation.id,
                'quotation_number': quotation.quotation_number,
                'client_name': quotation.client_name,
                'client_address': quotation.client_address,
                'quotation_date': quotation.quotation_date.isoformat(),
                'valid_until': quotation.valid_until.isoformat() if quotation.valid_until else None,
                'subtotal': quotation.subtotal,
                'paye_percentage': quotation.paye_percentage,
                'paye_amount': quotation.paye_amount,
                'total_amount': quotation.total_amount,
                'notes': quotation.notes,
                'status': quotation.status,
                'created_by': creator_name,
                'created_at': quotation.created_at.isoformat(),
                'updated_at': quotation.updated_at.isoformat(),
                'items': items_data
            }
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@quotation_bp.route('/<int:quotation_id>', methods=['PUT'])
@login_required
def update_quotation(quotation_id):
    error = require_admin()
    if error:
        return error

    try:
        data = request.get_json()
        quotation = Quotation.query.get(quotation_id)

        if not quotation:
            return jsonify({'error': 'Quotation not found'}), 404

        # Update basic fields
        if 'client_name' in data:
            quotation.client_name = data['client_name'].strip()
        if 'client_address' in data:
            quotation.client_address = data['client_address'].strip()
        if 'notes' in data:
            quotation.notes = data['notes'].strip()
        if 'status' in data:
            quotation.status = data['status']
        if 'valid_until' in data and data['valid_until']:
            quotation.valid_until = datetime.strptime(data['valid_until'], '%Y-%m-%d').date()

        # Update PAYE percentage if provided
        if 'paye_percentage' in data:
            quotation.paye_percentage = float(data['paye_percentage'])

        # Update items if provided
        if 'items' in data:
            # Delete existing items
            QuotationItem.query.filter_by(quotation_id=quotation.id).delete()

            # Recalculate totals
            subtotal, paye_amount, total_amount = calculate_totals(data['items'], quotation.paye_percentage)

            # Add new items
            for item_data in data['items']:
                quantity = float(item_data['quantity'])
                unit_price = float(item_data['unit_price'])
                total_price = quantity * unit_price

                item = QuotationItem(
                    quotation_id=quotation.id,
                    description=item_data['description'].strip(),
                    quantity=quantity,
                    unit_price=unit_price,
                    total_price=total_price
                )
                db.session.add(item)

            quotation.subtotal = subtotal
            quotation.paye_amount = paye_amount
            quotation.total_amount = total_amount

        quotation.updated_at = datetime.utcnow()
        db.session.commit()

        return jsonify({'message': 'Quotation updated successfully'}), 200

    except ValueError as e:
        return jsonify({'error': 'Invalid date format or numeric value'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@quotation_bp.route('/<int:quotation_id>', methods=['DELETE'])
@login_required
def delete_quotation(quotation_id):
    error = require_admin()
    if error:
        return error

    try:
        quotation = Quotation.query.get(quotation_id)

        if not quotation:
            return jsonify({'error': 'Quotation not found'}), 404

        db.session.delete(quotation)
        db.session.commit()

        return jsonify({'message': 'Quotation deleted successfully'}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@quotation_bp.route('/calculate-totals', methods=['POST'])
@login_required
def calculate_quotation_totals():
    """Endpoint to calculate totals for preview purposes"""
    error = require_admin()
    if error:
        return error

    try:
        data = request.get_json()

        if 'items' not in data:
            return jsonify({'error': 'Items are required'}), 400

        paye_percentage = float(data.get('paye_percentage', 5.0))
        subtotal, paye_amount, total_amount = calculate_totals(data['items'], paye_percentage)

        return jsonify({
            'subtotal': subtotal,
            'paye_percentage': paye_percentage,
            'paye_amount': paye_amount,
            'total_amount': total_amount
        }), 200

    except ValueError as e:
        return jsonify({'error': 'Invalid numeric value'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500
