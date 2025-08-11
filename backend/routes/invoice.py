from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from database import db
from models import Invoice, InvoiceItem
from datetime import datetime

invoice_bp = Blueprint('invoice', __name__)

def require_admin():
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    return None

@invoice_bp.route('/', methods=['POST'])
@login_required
def create_invoice():
    error = require_admin()
    if error:
        return error

    try:
        data = request.get_json()

        # Validation
        required_fields = ['invoice_number', 'client_name', 'invoice_date', 'items']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400

        # Check if invoice number already exists
        existing_invoice = Invoice.query.filter_by(invoice_number=data['invoice_number']).first()
        if existing_invoice:
            return jsonify({'error': 'Invoice number already exists'}), 400

        # Parse dates
        invoice_date = datetime.strptime(data['invoice_date'], '%Y-%m-%d').date()
        due_date = None
        if data.get('due_date'):
            due_date = datetime.strptime(data['due_date'], '%Y-%m-%d').date()

        # Create invoice
        invoice = Invoice(
            invoice_number=data['invoice_number'],
            client_name=data['client_name'].strip(),
            client_address=data.get('client_address', '').strip(),
            invoice_date=invoice_date,
            due_date=due_date,
            notes=data.get('notes', '').strip(),
            created_by=current_user.id
        )

        db.session.add(invoice)
        db.session.flush()  # Get the invoice ID

        # Add invoice items
        total_amount = 0
        items_data = data['items']

        for item_data in items_data:
            if not all(k in item_data for k in ['description', 'quantity', 'unit_price']):
                return jsonify({'error': 'Each item must have description, quantity, and unit_price'}), 400

            quantity = float(item_data['quantity'])
            unit_price = float(item_data['unit_price'])
            total_price = quantity * unit_price
            total_amount += total_price

            item = InvoiceItem(
                invoice_id=invoice.id,
                description=item_data['description'].strip(),
                quantity=quantity,
                unit_price=unit_price,
                total_price=total_price
            )
            db.session.add(item)

        invoice.total_amount = total_amount
        db.session.commit()

        return jsonify({
            'message': 'Invoice created successfully',
            'invoice': {
                'id': invoice.id,
                'invoice_number': invoice.invoice_number,
                'total_amount': invoice.total_amount
            }
        }), 201

    except ValueError as e:
        return jsonify({'error': 'Invalid date format or numeric value'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@invoice_bp.route('/', methods=['GET'])
@login_required
def get_all_invoices():
    error = require_admin()
    if error:
        return error

    try:
        search = request.args.get('search', '').strip()

        query = Invoice.query
        if search:
            query = query.filter(
                db.or_(
                    Invoice.invoice_number.contains(search),
                    Invoice.client_name.contains(search)
                )
            )

        invoices = query.order_by(Invoice.created_at.desc()).all()

        invoices_data = []
        for invoice in invoices:
            creator_name = invoice.creator.profile.full_name if invoice.creator.profile else invoice.creator.email

            invoices_data.append({
                'id': invoice.id,
                'invoice_number': invoice.invoice_number,
                'client_name': invoice.client_name,
                'invoice_date': invoice.invoice_date.isoformat(),
                'due_date': invoice.due_date.isoformat() if invoice.due_date else None,
                'total_amount': invoice.total_amount,
                'created_by': creator_name,
                'created_at': invoice.created_at.isoformat()
            })

        return jsonify({'invoices': invoices_data}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@invoice_bp.route('/<int:invoice_id>', methods=['GET'])
@login_required
def get_invoice_detail(invoice_id):
    error = require_admin()
    if error:
        return error

    try:
        invoice = Invoice.query.get(invoice_id)

        if not invoice:
            return jsonify({'error': 'Invoice not found'}), 404

        # Get invoice items
        items_data = []
        for item in invoice.items:
            items_data.append({
                'id': item.id,
                'description': item.description,
                'quantity': item.quantity,
                'unit_price': item.unit_price,
                'total_price': item.total_price
            })

        creator_name = invoice.creator.profile.full_name if invoice.creator.profile else invoice.creator.email

        return jsonify({
            'invoice': {
                'id': invoice.id,
                'invoice_number': invoice.invoice_number,
                'client_name': invoice.client_name,
                'client_address': invoice.client_address,
                'invoice_date': invoice.invoice_date.isoformat(),
                'due_date': invoice.due_date.isoformat() if invoice.due_date else None,
                'total_amount': invoice.total_amount,
                'notes': invoice.notes,
                'created_by': creator_name,
                'created_at': invoice.created_at.isoformat(),
                'updated_at': invoice.updated_at.isoformat(),
                'items': items_data
            }
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@invoice_bp.route('/<int:invoice_id>', methods=['PUT'])
@login_required
def update_invoice(invoice_id):
    error = require_admin()
    if error:
        return error

    try:
        data = request.get_json()
        invoice = Invoice.query.get(invoice_id)

        if not invoice:
            return jsonify({'error': 'Invoice not found'}), 404

        # Update basic fields
        if 'client_name' in data:
            invoice.client_name = data['client_name'].strip()
        if 'client_address' in data:
            invoice.client_address = data['client_address'].strip()
        if 'notes' in data:
            invoice.notes = data['notes'].strip()
        if 'due_date' in data and data['due_date']:
            invoice.due_date = datetime.strptime(data['due_date'], '%Y-%m-%d').date()

        # Update items if provided
        if 'items' in data:
            # Delete existing items
            InvoiceItem.query.filter_by(invoice_id=invoice.id).delete()

            # Add new items
            total_amount = 0
            for item_data in data['items']:
                quantity = float(item_data['quantity'])
                unit_price = float(item_data['unit_price'])
                total_price = quantity * unit_price
                total_amount += total_price

                item = InvoiceItem(
                    invoice_id=invoice.id,
                    description=item_data['description'].strip(),
                    quantity=quantity,
                    unit_price=unit_price,
                    total_price=total_price
                )
                db.session.add(item)

            invoice.total_amount = total_amount

        invoice.updated_at = datetime.utcnow()
        db.session.commit()

        return jsonify({'message': 'Invoice updated successfully'}), 200

    except ValueError as e:
        return jsonify({'error': 'Invalid date format or numeric value'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@invoice_bp.route('/<int:invoice_id>', methods=['DELETE'])
@login_required
def delete_invoice(invoice_id):
    error = require_admin()
    if error:
        return error

    try:
        invoice = Invoice.query.get(invoice_id)

        if not invoice:
            return jsonify({'error': 'Invoice not found'}), 404

        db.session.delete(invoice)
        db.session.commit()

        return jsonify({'message': 'Invoice deleted successfully'}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
