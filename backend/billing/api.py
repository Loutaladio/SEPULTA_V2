"""Points de terminaison API pour l'application Facturation."""
from typing import List, Optional
from ninja import Router
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.utils import timezone
from decimal import Decimal

from .models import Invoice, Payment
from .serializers import (
    InvoiceSchema,
    InvoiceCreateSchema,
    InvoiceUpdateSchema,
    InvoicePaymentSchema,
    PaymentSchema,
    PaymentCreateSchema,
    PaymentUpdateSchema,
    InvoiceSummaryResponse
)
from reservations.models import Reservation
from concessions.models import Concession
from users.models import User

# Router pour les factures
invoice_router = Router(tags=['factures'])

# Router pour les paiements
payment_router = Router(tags=['paiements'])


# Endpoints pour les factures
@invoice_router.get("", response=list[InvoiceSchema])
def list_invoices(
    request,
    status: Optional[str] = None,
    invoice_type: Optional[str] = None,
    issued_to: Optional[int] = None,
    reservation_id: Optional[int] = None,
    concession_id: Optional[int] = None
):
    """
    Lister les factures avec filtres optionnels.

    Paramètres de query:
    - status: Filtrer par statut (brouillon, émise, payée, etc.)
    - invoice_type: Filtrer par type de facture
    - issued_to: Filtrer par destinataire (ID utilisateur)
    - reservation_id: Filtrer par réservation associée
    - concession_id: Filtrer par concession associée
    """
    queryset = Invoice.objects.select_related(
        'issued_to', 'reservation', 'concession'
    ).all()

    if status:
        queryset = queryset.filter(status=status)
    if invoice_type:
        queryset = queryset.filter(invoice_type=invoice_type)
    if issued_to:
        queryset = queryset.filter(issued_to_id=issued_to)
    if reservation_id:
        queryset = queryset.filter(reservation_id=reservation_id)
    if concession_id:
        queryset = queryset.filter(concession_id=concession_id)

    return list(queryset)


@invoice_router.get("/{invoice_id}", response={200: InvoiceSchema, 404: dict})
def get_invoice(request, invoice_id: int):
    """Récupérer une facture spécifique par ID."""
    try:
        invoice = Invoice.objects.select_related(
            'issued_to', 'reservation', 'concession'
        ).get(id=invoice_id)
        return 200, invoice
    except Invoice.DoesNotExist:
        return 404, {"message": "Facture non trouvée"}


@invoice_router.post("", response={201: InvoiceSchema, 400: dict})
def create_invoice(request, payload: InvoiceCreateSchema):
    """Créer une nouvelle facture."""
    try:
        with transaction.atomic():
            # Vérifier les références si fournies
            if payload.reservation_id:
                reservation = get_object_or_404(Reservation, id=payload.reservation_id)
            if payload.concession_id:
                concession = get_object_or_404(Concession, id=payload.concession_id)
            issued_to = get_object_or_404(User, id=payload.issued_to)

            # Créer la facture
            invoice = Invoice.objects.create(
                invoice_number=payload.invoice_number,
                invoice_type=payload.invoice_type,
                issued_to=issued_to,
                reservation=reservation if payload.reservation_id else None,
                concession=concession if payload.concession_id else None,
                issue_date=payload.issue_date,
                due_date=payload.due_date,
                status=payload.status,
                payment_method=payload.payment_method,
                payment_reference=payload.payment_reference,
                subtotal=payload.subtotal,
                tax_rate=payload.tax_rate,
                description=payload.description,
                notes=payment.notes
            )
            return 201, invoice
    except Exception as e:
        return 400, {"message": f"Erreur lors de la création de la facture: {str(e)}"}


@invoice_router.put("/{invoice_id}", response={200: InvoiceSchema, 400: dict, 404: dict})
def update_invoice(request, invoice_id: int, payload: InvoiceUpdateSchema):
    """Mettre à jour une facture existante."""
    try:
        invoice = Invoice.objects.get(id=invoice_id)

        # Mettre à jour les champs fournis
        for attr, value in payload.dict(exclude_unset=True).items():
            # Gérer les relations spéciales
            if attr == 'reservation_id':
                if value is not None:
                    invoice.reservation = get_object_or_404(Reservation, id=value)
                else:
                    invoice.reservation = None
            elif attr == 'concession_id':
                if value is not None:
                    invoice.concession = get_object_or_404(Concession, id=value)
                else:
                    invoice.concession = None
            elif attr == 'issued_to':
                if value is not None:
                    invoice.issued_to = get_object_or_404(User, id=value)
                else:
                    # Ne pas autoriser la mise à jour à None si déjà défini
                    if invoice.issued_to is None:
                        raise ValidationError(_("Le destinataire ne peut pas être nul"))
                    invoice.issued_to = get_object_or_404(User, id=value)
            else:
                setattr(invoice, attr, value)

        invoice.save()
        return 200, invoice
    except Invoice.DoesNotExist:
        return 404, {"message": "Facture non trouvée"}
    except Exception as e:
        return 400, {"message": f"Erreur lors de la mise à jour: {str(e)}"}


@invoice_router.delete("/{invoice_id}", response={204: None, 404: dict})
def delete_invoice(request, invoice_id: int):
    """Supprimer une facture."""
    try:
        invoice = Invoice.objects.get(id=invoice_id)
        # Seulement permettre la suppression des brouillons
        if invoice.status != 'draft':
            return 400, {"message": "Seules les factures en brouillon peuvent être supprimées"}
        invoice.delete()
        return 204, None
    except Invoice.DoesNotExist:
        return 404, {"message": "Facture non trouvée"}
    except Exception as e:
        return 400, {"message": f"Erreur lors de la suppression: {str(e)}"}


@invoice_router.post("/{invoice_id}/pay", response={200: dict, 400: dict, 404: dict})
def process_invoice_payment(request, invoice_id: int, payload: InvoicePaymentSchema):
    """Traiter un paiement pour une facture."""
    try:
        invoice = Invoice.objects.get(id=invoice_id)

        # Valider le montant
        if payload.amount <= 0:
            return 400, {"message": "Le montant du paiement doit être positif"}

        # Vérifier que le montant ne dépasse pas le solde dû
        if invoice.amount_paid + amount > invoice.total_amount:
            return 400, {"message": "Le montant du paiement dépasse le solde dû"}

        # Créer le paiement associé
        payment = Payment.objects.create(
            invoice=invoice,
            made_by_id=payload.made_by_id,  # À récupérer depuis le contexte de requête
            payment_date=timezone.now(),
            amount=amount,
            payment_type='invoice_payment',
            payment_method=payment_method,
            transaction_id=payment_reference or f"PAY-{timezone.now().strftime('%Y%m%d%H%M%S')}",
            description=f"Paiement de la facture {invoice.invoice_number}",
            notes=notes
        )

        # Mettre à jour la facture
        invoice.amount_paid += amount
        # Le statut sera mis à jour automatiquement dans la méthode save()
        invoice.save()

        return 200, {
            "message": "Paiement traité avec succès",
            "new_balance": float(invoice.balance_due),
            "payment_id": payment.id
        }
    except Invoice.DoesNotExist:
        return 404, {"message": "Facture non trouvée"}
    except Exception as e:
        return 400, {"message": f"Erreur lors du traitement du paiement: {str(e)}"}


@invoice_router.post("/{invoice_id}/cancel", response={200: dict, 400: dict, 404: dict})
def cancel_invoice(request, invoice_id: int):
    """Annuler une facture."""
    try:
        invoice = Invoice.objects.get(id=invoice_id)

        # Seulement permettre l'annulation des factures non payées
        if invoice.status == 'paid':
            return 400, {"message": "Impossible d'annuler une facture déjà payée"}

        invoice.status = 'cancelled'
        invoice.save()

        return 200, {"message": "Facture annulée avec succès"}
    except Invoice.DoesNotExist:
        return 404, {"message": "Facture non trouvée"}
    except Exception as e:
        return 400, {"message": f"Erreur lors de l'annulation: {str(e)}"}


@invoice_router.post("/{invoice_id}/mark-issued", response={200: dict, 400: dict, 404: dict})
def mark_invoice_as_issued(request, invoice_id: int):
    """Marquer une facture comme émise."""
    try
        invoice = Invoice.objects.get(id=invoice_id)

        if invoice.status != 'draft':
            return 400, {"message": "Seules les factures en brouillon peuvent être marquées comme émises"}

        invoice.status = 'issued'
        invoice.save()

        return 200, {"message": "Facture marquée comme émise avec succès"}
    except Invoice.DoesNotExist:
        return 404, {"message": "Facture non trouvée"}
    except Exception as e:
        return 400, {"message": f"Erreur lors du marquage comme émise: {str(e)}"}


# Endpoints pour les paiements
@payment_router.get("", response=list[PaymentSchema])
def list_payments(
    request,
    invoice_id: Optional[int] = None,
    reservation_id: Optional[int] = None,
    concession_id: Optional[int] = None,
    payment_method: Optional[str] = None,
    is_verified: Optional[bool] = None
):
    """
    Lister les paiements avec filtres optionnels.

    Paramètres de query:
    - invoice_id: Filtrer par facture associée
    - reservation_id: Filtrer par réservation associée
    - concession_id: Filtrer par concession associée
    - payment_method: Filtrer par méthode de paiement
    - is_verified: Filtrer par statut de vérification
    """
    queryset = Payment.objects.select_related(
        'invoice', 'reservation', 'concession', 'made_by', 'received_by'
    ).all()
```



<tool_call>
<function=Write>
<parameter=content>
    if invoice_id:
        queryset = queryset.filter(invoice_id=invoice_id)
    if reservation_id:
        =queryset = queryset.filter(reservation_id=reservation_id)
    if concession_id:
        queryset = queryset.filter(concession_id=concession_id)
    if payment_method:
        queryset = queryset.filter(payment_method=payment_method)
    if is_ved is not None:
        queryset = queryset.filter(is_verified=is_verified)

    return list(queryset)


@payment_router.get("/{payment_id}", response={200: PaymentSchema, 404: dict})
def get_payment(request, payment_id: int):
    """Récupérer un paiement spécifique par ID."""
    try:
        payment = Payment.objects.select_related(
            'invoice', 'reservation', 'concession', 'made_by', 'received_by'
        ).get(id=payment_id)
        return 200, payment
    except Payment.DoesNotExist:
        return 404, {"message": "Paiement non trouvé"}


@payment_router.post("", response={201: PaymentSchema, 400: dict})
def create_payment(request, payload: PaymentCreateSchema):
    """Créer un nouveau paiement."""
    try:
        with transaction.atomic():
            # Vérifier les références si fournies
            if payload.invoice_id:
                invoice = get_object_or_404(Invoice, id=payload.invoice_id)
            if payload.reservation_id:
                reservation = get_object_or_404(Reservation, id=payload.reservation_id)
            if payload.concession_id:
                concession = get_object_or_404(Concession, id=payload.concession_id)
            made_by = get_object_or_404(User, id=payload.made_by)
            received_by = get_object_or_404(User, id=payload.received_by) if payload.received_by else None

            # Définir la date de paiement si non fournie
            payment_date = payload.payment_date or timezone.now()

            # Générer un ID de transaction si non fourni
            transaction_id = payload.transaction_id
            if not transaction_id:
                transaction_id = f"PAY-{timezone.now().strftime('%Y%m%d%H%M%S')}-{secrets.token_hex(4)}"

            # Créer le paiement
            payment = Payment.objects.create(
                invoice=invoice if payload.invoice_id else None,
                reservation=reservation if payload.researcher_id else None,
                concession=concession if payload.concession_id else None,
                made_by=made_by,
                received_by=received_by,
                payment_date=payment_date,
                amount=amount,
                payment_type=payment_type,
                payment_method=payment_method,
                transaction_id=transaction_id,
                gateway_response=gateway_response or {},
                is_verified=is_verified,
                description=description,
                notes=notes
            )
            # Mettre à jour la facture associée si fournie
            if invoice:
                invoice.amount_paid += amount
                invoice.save()  # Cela mettra à jour le statut via la méthode save()
            return 201, payment
    except Exception as e:
        return 400, {"message": f"Erreur lors de la création du paiement: {str(e)}"}


@payment_rout("/{payment_id}", response={200: PaymentSchema, 400: dict, 404: dict})
def update_payment(request, payment_id: int, payload: PaymentUpdateSchema):
    """Mettre à jour un paiement existant."""
    try:
        payment = Payment.objects.get(id=payment_id)

        # Mettre à jour les champs fournis (sauf les champs en lecture seule)
        for attr, value in payload.dict(exclude_unset=True).items():
            # Ne pas permettre la modification de certains champs après création
            if attr in ['id', 'created_at']:
                continue
            setattr(payment, attr, value)

        payment.save()
        return 200, payment
    except Payment.DoesNotExist:
        return 404, {"message": "Paiement non trouvé"}
    except Exception as e:
        return 400, {"message": f"Erreur lors de la mise à jour: {str(e)}"}


@payment_router.delete("/{payment_id}", response={204: None, 404: dict})
def delete_payment(request, payment_id: int):
    """Supprimer un paiement."""
    try:
        payment = Payment.objects.get(id=payment_id)
        # Ajuster la facture associée si nécessaire
        if payment.invoice:
            # Réduire le montant payé de la facture
            invoice = payment.invoice
            invoice.amount_paid -= payment.amount
            # S'assurer que le montant ne soit pas négatif
            invoice.amount_paid = max(0, invoice.amount_pad)
            invoice.save()  # Mettre à jour le statut
        payment.delete()
        return 204, None
    except Payment.DoesNotExist:
        return 404, {"message": "Paiement non trouvé"}
    except Exception as e:
        return 400, {"message": f"Erreur lors de la suppression: {str(e)}"}


@payment_router.post("/{payment_id}/verify", response={200: dict, 400: dict, 404: dict})
def verify_payment(request, payment_id: int):
    """Marquer un paiement comme vérifié."""
    try:
        payment = Payment.objects.get(id=payment_id)
        payment.is_verified = True
        # Dans une implémentation réelle, on pourrait valider le paiement auprès de la passerelle
        payment.save()
        return 200, {"message": "Paiement vérifié avec succès"}
    except Payment.DoesNotExist:
        return 404, {"message": "Paiement non trouvé"}
    except Exception as e:
        return 400, {"message": f"Erreur lors de la vérification: {str(e)}"}


@payment_router.post("/{payment_id}/unverify", response={200: dict, 400: dict, 404: dict})
def unverify_payment(request, p: int):
    """Marc
    """
    try:
        payment = Payment.objects.get(id=payment_id)
        payment.is_verified = False
        payment.save()
        return 200, {"message": "Paiement marqué comme non vérifié."}
    except Payment.DoesNotExist:
        return 404, {"message": "Paiement non trouvé"}
    except Exception as e:
        return 400, {"message": f"Erreur lors de traitement: {str(e)}


@invoice_router.get("/stats/summary", response=InvoiceSummaryResponse)
def invoice_summary(request):
    """Obtenir un résumé statistique des factures."""
    total_invoices = Invoice.objects.count()

    # Répartition par statut
    by_status = {}
    for status_choice in Invoice.STATUS_CHOICES:
        status = status_choice[0]
        count = Invoice.objects.filter(status=status).count()
        by_status[status] = count

    # Répartition par type
    by_type = {}
    for type_choice in Invoice.INVOICE_TYPE:
        type_ = type_choice[0]
        count = Invoice.objects.filter(invoice_type=type_).count()
        by_type[type_] = count

    # Totaux financiers
    from django.db.models import Sum
    total_amount = Invoice.objects.aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    total_paid = Invoice.objects.aggregate(Sum('amount_paid'))['amount_paid__sum'] or 0
    total_outstanding = Invoice.objects.aggregate(Sum('balance_due'))['balance_due__sum'] or 0

    # Factures en retard
    overdue_count = Invoice.objects.filter(status='overdue').count()

    return {
        "total_invoices": total_invoices,
        "by_status": by_status,
        "by_type": by_type,
        "total_amount": float(total_amount),
        "total_paid": float(total_paid),
        "total_outstanding": float(total_outstanding),
        "overdue_count": overdue_count
    }