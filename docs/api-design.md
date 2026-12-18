# DataPulse REST API Design

**Base URL:** `https://api.datapulse.io/api/v1`  
**Content-Type:** `application/json`

---

## 1. All Endpoints and HTTP Methods

### Sources
| Action | HTTP Method | Endpoint |
| :--- | :--- | :--- |
| Create a source | `POST` | `/api/v1/sources` |
| List sources | `GET` | `/api/v1/sources` |
| Retrieve a source | `GET` | `/api/v1/sources/{source_id}` |
| Update a source | `PATCH` | `/api/v1/sources/{source_id}` |
| Delete a source | `DELETE` | `/api/v1/sources/{source_id}` |

### Collections
| Action | HTTP Method | Endpoint |
| :--- | :--- | :--- |
| Start a collection | `POST` | `/api/v1/collections` |
| List collections | `GET` | `/api/v1/collections` |
| Retrieve a collection | `GET` | `/api/v1/collections/{collection_id}` |
| Cancel a collection | `POST` | `/api/v1/collections/{collection_id}/cancel` |

### Records
| Action | HTTP Method | Endpoint |
| :--- | :--- | :--- |
| List records (with filter & pagination) | `GET` | `/api/v1/records` |
| Retrieve a record | `GET` | `/api/v1/records/{record_id}` |

---

## 2. Expected Request Bodies

### 2.1 Create a Source (`POST /api/v1/sources`)
* `name` (string, required): Unique human-readable name for the source.
* `type` (string, required): Ingestion connector type (`webhook`, `rest_api`, `s3`).
* `config` (object, required): Connector-specific configuration settings.
* `is_active` (boolean, optional, default: `true`): Whether the source can run collections.

```json
{
  "name": "Stripe Production Events",
  "type": "webhook",
  "config": {
    "endpoint_url": "https://api.stripe.com/v1/events",
    "poll_interval_seconds": 300
  },
  "is_active": true
}
```

### 2.2 Update a Source (`PATCH /api/v1/sources/{source_id}`)
All fields are optional; only provided fields will be updated.
* `name` (string, optional)
* `config` (object, optional)
* `is_active` (boolean, optional)

```json
{
  "name": "Stripe Production Events (Updated)",
  "is_active": false
}
```

### 2.3 Start a Collection (`POST /api/v1/collections`)
* `source_id` (UUID, required): The ID of the active source to collect from.
* `parameters` (object, optional): Runtime overrides for the collection run (e.g., cursor or date bounds).

```json
{
  "source_id": "a1b2c3d4-e5f6-7890-1234-567890abcdef",
  "parameters": {
    "since": "2026-12-15T00:00:00Z"
  }
}
```

### 2.4 Other Endpoints
* `GET` endpoints, `DELETE /api/v1/sources/{source_id}`, and `POST /api/v1/collections/{collection_id}/cancel` **do not accept a request body**.

---

## 3. Example Response Bodies

### 3.1 Sources

**Create / Retrieve / Update Source (`201 Created` or `200 OK`):**
```json
{
  "id": "a1b2c3d4-e5f6-7890-1234-567890abcdef",
  "name": "Stripe Production Events",
  "type": "webhook",
  "config": {
    "endpoint_url": "https://api.stripe.com/v1/events",
    "poll_interval_seconds": 300
  },
  "is_active": true,
  "created_at": "2026-12-16T12:00:00Z",
  "updated_at": "2026-12-16T12:00:00Z"
}
```

**List Sources (`200 OK`):**
```json
{
  "items": [
    {
      "id": "a1b2c3d4-e5f6-7890-1234-567890abcdef",
      "name": "Stripe Production Events",
      "type": "webhook",
      "config": {
        "endpoint_url": "https://api.stripe.com/v1/events",
        "poll_interval_seconds": 300
      },
      "is_active": true,
      "created_at": "2026-12-16T12:00:00Z",
      "updated_at": "2026-12-16T12:00:00Z"
    }
  ],
  "pagination": {
    "total": 1,
    "limit": 20,
    "offset": 0
  }
}
```

### 3.2 Collections

**Start Collection (`202 Accepted`):**
```json
{
  "id": "99887766-5544-3322-1100-ffeeddccbbaa",
  "source_id": "a1b2c3d4-e5f6-7890-1234-567890abcdef",
  "status": "pending",
  "records_collected": 0,
  "parameters": {
    "since": "2026-12-15T00:00:00Z"
  },
  "error_message": null,
  "started_at": null,
  "completed_at": null,
  "created_at": "2026-12-16T12:20:00Z"
}
```

**Retrieve / Cancel Collection (`200 OK`):**
```json
{
  "id": "99887766-5544-3322-1100-ffeeddccbbaa",
  "source_id": "a1b2c3d4-e5f6-7890-1234-567890abcdef",
  "status": "cancelled",
  "records_collected": 58,
  "parameters": {
    "since": "2026-12-15T00:00:00Z"
  },
  "error_message": "Cancelled by user request.",
  "started_at": "2026-12-16T12:20:02Z",
  "completed_at": "2026-12-16T12:20:30Z",
  "created_at": "2026-12-16T12:20:00Z"
}
```

**List Collections (`200 OK`):**
```json
{
  "items": [
    {
      "id": "99887766-5544-3322-1100-ffeeddccbbaa",
      "source_id": "a1b2c3d4-e5f6-7890-1234-567890abcdef",
      "status": "completed",
      "records_collected": 142,
      "parameters": {
        "since": "2026-12-15T00:00:00Z"
      },
      "error_message": null,
      "started_at": "2026-12-16T12:20:02Z",
      "completed_at": "2026-12-16T12:20:45Z",
      "created_at": "2026-12-16T12:20:00Z"
    }
  ],
  "pagination": {
    "total": 1,
    "limit": 20,
    "offset": 0
  }
}
```

### 3.3 Records

**Retrieve Record (`200 OK`):**
```json
{
  "id": "11112222-3333-4444-5555-666677778888",
  "source_id": "a1b2c3d4-e5f6-7890-1234-567890abcdef",
  "collection_id": "99887766-5544-3322-1100-ffeeddccbbaa",
  "external_id": "evt_1Q2w3E4r5T6y7U8i",
  "payload": {
    "event_type": "charge.succeeded",
    "amount": 4999,
    "currency": "usd"
  },
  "collected_at": "2026-12-16T12:20:10Z"
}
```

**List Records (`200 OK`):**
```json
{
  "items": [
    {
      "id": "11112222-3333-4444-5555-666677778888",
      "source_id": "a1b2c3d4-e5f6-7890-1234-567890abcdef",
      "collection_id": "99887766-5544-3322-1100-ffeeddccbbaa",
      "external_id": "evt_1Q2w3E4r5T6y7U8i",
      "payload": {
        "event_type": "charge.succeeded",
        "amount": 4999,
        "currency": "usd"
      },
      "collected_at": "2026-12-16T12:20:10Z"
    }
  ],
  "pagination": {
    "total": 142,
    "limit": 20,
    "offset": 0
  }
}
```

### 3.4 Standard Error Response (`4xx` / `5xx`)
```json
{
  "error": {
    "code": "RESOURCE_NOT_FOUND",
    "message": "Source with ID '550e8400-e29b-41d4-a716-446655440000' was not found.",
    "details": []
  }
}
```

---

## 4. Appropriate HTTP Status Codes

### Success Codes
* **`200 OK`**: Returned for successful `GET` requests, `PATCH /sources/{source_id}`, and `POST /collections/{collection_id}/cancel`.
* **`201 Created`**: Returned when a new source is created via `POST /sources`.
* **`202 Accepted`**: Returned by `POST /collections` because data collection runs asynchronously in the background.
* **`204 No Content`**: Returned by `DELETE /sources/{source_id}` upon successful deletion (empty response body).

### Client Error Codes
* **`400 Bad Request`**: Malformed JSON syntax or business rule violation (e.g., trying to start a collection on an inactive source).
* **`404 Not Found`**: The requested `source_id`, `collection_id`, or `record_id` does not exist.
* **`409 Conflict`**: State conflict, such as creating a duplicate source name, deleting a source with an active collection, starting a collection when one is already `running`, or cancelling a collection that is already `completed`.
* **`422 Unprocessable Entity`**: Schema or type validation failure (e.g., invalid UUID format, missing required field, or `limit` exceeding maximum bounds).

### Server Error Codes
* **`500 Internal Server Error`**: Unexpected unhandled server exception.

---

## 5. Query Parameters for Filtering and Pagination

### 5.1 Pagination Parameters (All `GET` List Endpoints)
Applied to `GET /sources`, `GET /collections`, and `GET /records`:

| Parameter | Type | Required | Default | Constraints | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `limit` | `integer` | No | `20` | `1 <= limit <= 100` | Maximum number of items to return per page. |
| `offset` | `integer` | No | `0` | `offset >= 0` | Number of items to skip before starting to collect the result set. |

### 5.2 Filtering Parameters

#### `GET /api/v1/sources`
| Parameter | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `is_active` | `boolean` | No | Filter sources by active status (`true` or `false`). |
| `type` | `string` | No | Filter sources by connector type (`webhook`, `rest_api`, `s3`). |

#### `GET /api/v1/collections`
| Parameter | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `source_id` | `UUID` | No | Filter collection runs belonging to a specific source. |
| `status` | `string` | No | Filter by run status (`pending`, `running`, `completed`, `failed`, `cancelled`). |

#### `GET /api/v1/records`
| Parameter | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `source_id` | `UUID` | No | Filter records originating from a specific source. |
| `collection_id` | `UUID` | No | Filter records ingested during a specific collection run. |
| `collected_after` | `ISO 8601 datetime` | No | Inclusive lower bound for record ingestion timestamp (e.g., `2026-12-16T00:00:00Z`). |
| `collected_before` | `ISO 8601 datetime` | No | Inclusive upper bound for record ingestion timestamp (e.g., `2026-12-16T23:59:59Z`). |

**Example Filtered & Paginated Request:**
```http
GET /api/v1/records?source_id=a1b2c3d4-e5f6-7890-1234-567890abcdef&limit=20&offset=40
```