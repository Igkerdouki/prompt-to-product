use axum::{
    extract::{Path, State},
    http::StatusCode,
    response::IntoResponse,
    routing::{get, post},
    Json, Router,
};
use serde::{Deserialize, Serialize};
use std::sync::Arc;
use tower_http::cors::{Any, CorsLayer};
use tracing::info;

mod tripo;
mod error;

use error::AppError;
use tripo::TripoClient;

/// Application state shared across handlers
#[derive(Clone)]
struct AppState {
    tripo: Arc<TripoClient>,
}

#[tokio::main]
async fn main() {
    // Initialize tracing
    tracing_subscriber::fmt::init();

    // Load environment variables
    dotenvy::dotenv().ok();

    let api_key = std::env::var("TRIPO_API_KEY")
        .expect("TRIPO_API_KEY must be set in environment or .env file");

    let tripo_client = TripoClient::new(api_key);

    let state = AppState {
        tripo: Arc::new(tripo_client),
    };

    // CORS layer for frontend
    let cors = CorsLayer::new()
        .allow_origin(Any)
        .allow_methods(Any)
        .allow_headers(Any);

    let app = Router::new()
        .route("/", get(health))
        .route("/generate", post(generate))
        .route("/status/{task_id}", get(status))
        .route("/models", get(list_models))
        .layer(cors)
        .with_state(state);

    let addr = "0.0.0.0:8001";
    info!("Starting server at http://{}", addr);

    let listener = tokio::net::TcpListener::bind(addr).await.unwrap();
    axum::serve(listener, app).await.unwrap();
}

// ============================================================================
// Request/Response Types (strongly typed)
// ============================================================================

#[derive(Debug, Serialize)]
struct HealthResponse {
    status: &'static str,
    service: &'static str,
    api_provider: &'static str,
}

#[derive(Debug, Deserialize)]
struct GenerateRequest {
    prompt: String,
    #[serde(default = "default_art_style")]
    art_style: ArtStyle,
}

fn default_art_style() -> ArtStyle {
    ArtStyle::Realistic
}

#[derive(Debug, Deserialize, Serialize, Clone, Copy)]
#[serde(rename_all = "lowercase")]
enum ArtStyle {
    Realistic,
    Cartoon,
    Sculpture,
    Pbr,
}

impl ArtStyle {
    fn as_str(&self) -> &'static str {
        match self {
            ArtStyle::Realistic => "realistic",
            ArtStyle::Cartoon => "cartoon",
            ArtStyle::Sculpture => "sculpture",
            ArtStyle::Pbr => "pbr",
        }
    }
}

#[derive(Debug, Serialize)]
struct TaskResponse {
    task_id: String,
    status: &'static str,
    message: &'static str,
}

#[derive(Debug, Serialize)]
struct ModelResponse {
    task_id: String,
    status: String,
    #[serde(skip_serializing_if = "Option::is_none")]
    model_url: Option<String>,
    #[serde(skip_serializing_if = "Option::is_none")]
    thumbnail_url: Option<String>,
    progress: u8,
}

// ============================================================================
// Handlers
// ============================================================================

async fn health() -> Json<HealthResponse> {
    Json(HealthResponse {
        status: "healthy",
        service: "prompt-to-product",
        api_provider: "tripo3d",
    })
}

async fn generate(
    State(state): State<AppState>,
    Json(request): Json<GenerateRequest>,
) -> Result<Json<TaskResponse>, AppError> {
    info!("Generating 3D model for prompt: {}", request.prompt);

    let task_id = state
        .tripo
        .create_text_to_3d(&request.prompt, request.art_style.as_str())
        .await?;

    Ok(Json(TaskResponse {
        task_id,
        status: "pending",
        message: "3D generation started",
    }))
}

async fn status(
    State(state): State<AppState>,
    Path(task_id): Path<String>,
) -> Result<Json<ModelResponse>, AppError> {
    let task_status = state.tripo.get_task_status(&task_id).await?;

    Ok(Json(ModelResponse {
        task_id,
        status: task_status.status,
        model_url: task_status.model_url,
        thumbnail_url: task_status.thumbnail_url,
        progress: task_status.progress,
    }))
}

async fn list_models(
    State(state): State<AppState>,
) -> Result<impl IntoResponse, AppError> {
    let models = state.tripo.list_tasks().await?;
    Ok(Json(models))
}
