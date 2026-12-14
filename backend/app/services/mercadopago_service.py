import json
import sqlite3
import urllib.error
import urllib.request
import uuid

from flask import current_app

from ..database import get_db
from ..models.contract import get_contract


MERCADO_PAGO_API = "https://api.mercadopago.com"


class MercadoPagoError(ValueError):
    def __init__(self, message, status_code=400):
        super().__init__(message)
        self.status_code = status_code


def _request_mercadopago(path, payload=None):
    access_token = current_app.config["MERCADOPAGO_ACCESS_TOKEN"]
    if not access_token:
        raise MercadoPagoError(
            "Mercado Pago no está configurado. Agrega MERCADOPAGO_ACCESS_TOKEN en backend/.env.",
            503,
        )

    body = None if payload is None else json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        f"{MERCADO_PAGO_API}{path}",
        data=body,
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
            "X-Idempotency-Key": str(uuid.uuid4()),
        },
        method="GET" if payload is None else "POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        error.read()
        raise MercadoPagoError(
            f"Mercado Pago rechazó la solicitud (HTTP {error.code}). Verifica la configuración de la cuenta.",
            502,
        ) from error
    except urllib.error.URLError as error:
        raise MercadoPagoError(
            "No se pudo conectar con Mercado Pago. Intenta nuevamente.",
            502,
        ) from error
    except json.JSONDecodeError as error:
        raise MercadoPagoError(
            "Mercado Pago devolvió una respuesta inválida.",
            502,
        ) from error
    if not isinstance(result, dict):
        raise MercadoPagoError(
            "Mercado Pago devolvió una respuesta inválida.",
            502,
        )
    return result


def create_checkout_preference(contract_id, user_id):
    contract = get_contract(contract_id)
    if not contract:
        raise MercadoPagoError("No se encontró el contrato.")
    if contract["user_id"] != user_id:
        raise MercadoPagoError("No tienes permiso para pagar este contrato.")
    if contract["status"] != "open":
        raise MercadoPagoError("El contrato ya está cerrado.")
    if not contract["pickup_acknowledged_at"]:
        raise MercadoPagoError("El contrato debe aceptarse al retirar el vehículo antes de pagar.")

    database = get_db()
    paid = database.execute(
        "SELECT COALESCE(SUM(amount_ars), 0) AS total FROM payments WHERE contract_id = ?",
        (contract_id,),
    ).fetchone()["total"]
    amount = contract["total_ars"] - paid
    if amount <= 0:
        raise MercadoPagoError("El contrato ya está pagado.")

    pending = database.execute(
        """
        SELECT external_reference, preference_id, checkout_url
        FROM payment_attempts
        WHERE contract_id = ? AND user_id = ? AND status = 'pending'
        ORDER BY created_at DESC LIMIT 1
        """,
        (contract_id, user_id),
    ).fetchone()
    if pending:
        return {
            "external_reference": pending["external_reference"],
            "preference_id": pending["preference_id"],
            "checkout_url": pending["checkout_url"],
        }

    return_url = current_app.config["MERCADOPAGO_RETURN_URL"].rstrip("/")
    if not return_url.startswith(("http://", "https://")):
        raise MercadoPagoError(
            "Configura MERCADOPAGO_RETURN_URL con la dirección pública del frontend.",
            503,
        )
    payer = database.execute(
        "SELECT email FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()
    external_reference = uuid.uuid4().hex
    preference = _request_mercadopago(
        "/checkout/preferences",
        {
            "items": [
                {
                    "id": f"contract-{contract_id}",
                    "title": f"Alquiler {contract['brand']} {contract['model']}",
                    "quantity": 1,
                    "currency_id": "ARS",
                    "unit_price": amount,
                }
            ],
            "payer": {"email": payer["email"]},
            "external_reference": external_reference,
            "back_urls": {
                "success": f"{return_url}/?mp_status=success&contract_id={contract_id}",
                "pending": f"{return_url}/?mp_status=pending&contract_id={contract_id}",
                "failure": f"{return_url}/?mp_status=failure&contract_id={contract_id}",
            },
            "auto_return": "approved",
        },
    )
    preference_id = preference.get("id")
    access_token = current_app.config["MERCADOPAGO_ACCESS_TOKEN"]
    checkout_url = preference.get(
        "sandbox_init_point" if access_token.startswith("TEST-") else "init_point"
    )
    if not isinstance(preference_id, str) or not isinstance(checkout_url, str):
        raise MercadoPagoError(
            "Mercado Pago no devolvió un enlace de pago válido para este entorno.",
            502,
        )
    database.execute(
        """
        INSERT INTO payment_attempts (
            external_reference, contract_id, user_id, amount_ars,
            preference_id, checkout_url
        ) VALUES (?, ?, ?, ?, ?, ?)
        """,
        (external_reference, contract_id, user_id, amount, preference_id, checkout_url),
    )
    database.commit()
    return {
        "external_reference": external_reference,
        "preference_id": preference_id,
        "checkout_url": checkout_url,
    }


def verify_checkout_payment(contract_id, user_id, payment_id, external_reference):
    if not isinstance(payment_id, str) or not payment_id.isdigit():
        raise MercadoPagoError("El identificador del pago no es válido.")
    if not isinstance(external_reference, str) or not external_reference:
        raise MercadoPagoError("Falta la referencia del pago.")

    payment = _request_mercadopago(f"/v1/payments/{payment_id}")
    if payment.get("external_reference") != external_reference:
        raise MercadoPagoError("El pago no coincide con la referencia de esta reserva.")

    database = get_db()
    attempt = database.execute(
        """
        SELECT * FROM payment_attempts
        WHERE external_reference = ? AND contract_id = ? AND user_id = ?
        """,
        (external_reference, contract_id, user_id),
    ).fetchone()
    if not attempt:
        raise MercadoPagoError("No se encontró un intento de pago asociado a este contrato.")
    if payment.get("currency_id") != "ARS":
        raise MercadoPagoError("La moneda del pago no coincide con el contrato.")
    try:
        paid_amount = int(round(float(payment.get("transaction_amount"))))
    except (TypeError, ValueError) as error:
        raise MercadoPagoError("El importe informado por Mercado Pago no es válido.") from error
    if paid_amount != attempt["amount_ars"]:
        raise MercadoPagoError("El importe pagado no coincide con el saldo del contrato.")

    status = payment.get("status")
    if status != "approved":
        database.execute(
            "UPDATE payment_attempts SET status = ? WHERE external_reference = ?",
            (status or "unknown", external_reference),
        )
        database.commit()
        return {"status": status or "unknown", "contract": None}

    contract = get_contract(contract_id)
    if not contract["pickup_acknowledged_at"] or contract["status"] != "open":
        raise MercadoPagoError("El contrato ya no está habilitado para recibir pagos.")
    try:
        database.execute("BEGIN IMMEDIATE")
        existing_payment = database.execute(
            "SELECT contract_id FROM payments WHERE provider_payment_id = ?",
            (payment_id,),
        ).fetchone()
        if existing_payment:
            if existing_payment["contract_id"] != contract_id:
                raise MercadoPagoError("El pago ya fue asociado a otro contrato.")
        else:
            total_paid = database.execute(
                "SELECT COALESCE(SUM(amount_ars), 0) AS total FROM payments WHERE contract_id = ?",
                (contract_id,),
            ).fetchone()["total"]
            if paid_amount > contract["total_ars"] - total_paid:
                raise MercadoPagoError("El pago supera el saldo pendiente del contrato.")
            database.execute(
                """
                INSERT INTO payments (contract_id, amount_ars, method, provider_payment_id)
                VALUES (?, ?, 'Mercado Pago', ?)
                """,
                (contract_id, paid_amount, payment_id),
            )
        database.execute(
            """
            UPDATE payment_attempts
            SET status = 'approved', provider_payment_id = ?
            WHERE external_reference = ?
            """,
            (payment_id, external_reference),
        )
        database.commit()
    except (sqlite3.IntegrityError, MercadoPagoError):
        database.rollback()
        raise
    return {"status": "approved", "contract": get_contract(contract_id)}
