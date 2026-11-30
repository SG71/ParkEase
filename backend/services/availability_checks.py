from models import AvailableStatus

def validate_lot_active(lot):
    if not lot:
        return "Parking lot not found", 404

    if lot.available != AvailableStatus.ACTIVE:
        return "Parking lot is not active", 400

    return None

def validate_lot_blockable(lot):
    if lot.available == AvailableStatus.BLOCK:
        return "Lot is already blocked", 400

    if lot.available == AvailableStatus.PENDING:
        return "Lot is already pending", 400

    if lot.available == AvailableStatus.DELETE:
        return "Lot is deleted", 400

    return None

def validate_lot_deletable(lot):
    if lot.available == AvailableStatus.PENDING:
        return "Lot blocking is already pending", 400

    if lot.available == AvailableStatus.DELETE:
        return "Lot is deleted", 400

    return None

def validate_floor_active(floor):
    if not floor:
        return "Floor not found", 404

    if floor.available == AvailableStatus.DELETE:
        return "Floor is deleted", 400

    if floor.available != AvailableStatus.ACTIVE:
        return f"Floor is not active", 400

    return None


def validate_floor_blockable(floor):
    if floor.available == AvailableStatus.BLOCK:
        return "Floor is already blocked", 400

    if floor.available == AvailableStatus.PENDING:
        return "Floor is already pending", 400

    if floor.available == AvailableStatus.DELETE:
        return "Floor is deleted", 400

    return None

def validate_floor_deletable(floor):
    if floor.available == AvailableStatus.PENDING:
        return "Floor is already pending", 400

    if floor.available == AvailableStatus.DELETE:
        return "Floor is deleted", 400

    return None

def validate_spot_blockable(spot):
    if not spot:
        return "Spot not found", 404

    if spot.available == AvailableStatus.BLOCK:
        return "Spot already blocked", 400

    if spot.available == AvailableStatus.DELETE:
        return "Spot already deleted", 400

    if spot.available == AvailableStatus.PENDING:
        return "Spot action already pending", 400

    return None

def validate_spot_deletable(spot):
    if spot.available == AvailableStatus.PENDING:
        return "Spot is already pending", 400

    if spot.available == AvailableStatus.DELETE:
        return "Spot is deleted", 400

    return None