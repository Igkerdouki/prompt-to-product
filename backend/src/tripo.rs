use crate::error::AppError;
use reqwest::Client;
use serde::{Deserialize, Serialize};
use tracing::debug;

const TRIPO_BASE_URL: &str = "https://api.tripo3d.ai/v2/openapi";

/// Strongly-typed Tripo3D API client
pub struct TripoClient {
    client: Client,
    api_key: String,
}

impl TripoClient {
    pub fn new(api_key: String) -> Self {
        Self {
            client: Client::new(),
            api_key,
        }
    }

    /// Create a text-to-3D generation task
    pub async fn create_text_to_3d(
        &self,
        prompt: &str,
        style: &str,
    ) -> Result<String, AppError> {
        let request_body = CreateTaskRequest {
            task_type: "text_to_model",
            prompt,
            negative_prompt: "low quality, blurry, distorted, ugly",
            model_version: "v2.5",
        };

        let response = self
            .client
            .post(format!("{}/task", TRIPO_BASE_URL))
            .header("Authorization", format!("Bearer {}", self.api_key))
            .header("Content-Type", "application/json")
            .json(&request_body)
            .send()
            .await?;

        let status = response.status();
        let body = response.text().await?;

        debug!("Tripo create response: {} - {}", status, body);

        if !status.is_success() {
            return Err(AppError::TripoApi(format!(
                "Failed to create task: {} - {}",
                status, body
            )));
        }

        let result: TripoResponse<CreateTaskData> =
            serde_json::from_str(&body).map_err(|e| AppError::TripoApi(e.to_string()))?;

        if result.code != 0 {
            return Err(AppError::TripoApi(format!(
                "API error code {}: {:?}",
                result.code, result.message
            )));
        }

        result
            .data
            .map(|d| d.task_id)
            .ok_or_else(|| AppError::TripoApi("No task_id in response".to_string()))
    }

    /// Get the status of a generation task
    pub async fn get_task_status(&self, task_id: &str) -> Result<TaskStatus, AppError> {
        let response = self
            .client
            .get(format!("{}/task/{}", TRIPO_BASE_URL, task_id))
            .header("Authorization", format!("Bearer {}", self.api_key))
            .send()
            .await?;

        let status = response.status();
        let body = response.text().await?;

        debug!("Tripo status response: {} - {}", status, body);

        if status.as_u16() == 404 {
            return Err(AppError::NotFound(format!("Task {} not found", task_id)));
        }

        if !status.is_success() {
            return Err(AppError::TripoApi(format!(
                "Failed to get task status: {} - {}",
                status, body
            )));
        }

        let result: TripoResponse<TaskStatusData> =
            serde_json::from_str(&body).map_err(|e| AppError::TripoApi(e.to_string()))?;

        let data = result
            .data
            .ok_or_else(|| AppError::TripoApi("No data in response".to_string()))?;

        // Map Tripo status to our status
        let status_str = match data.status.as_str() {
            "success" => "SUCCEEDED",
            "failed" => "FAILED",
            "running" | "queued" => "PROCESSING",
            other => other,
        };

        Ok(TaskStatus {
            status: status_str.to_string(),
            progress: data.progress.unwrap_or(0),
            model_url: data.output.as_ref().and_then(|o| o.model.clone()),
            thumbnail_url: data.output.as_ref().and_then(|o| o.rendered_image.clone()),
        })
    }

    /// List recent tasks (Tripo doesn't have this - return empty for now)
    pub async fn list_tasks(&self) -> Result<serde_json::Value, AppError> {
        // Tripo API doesn't have a list endpoint in their free tier
        Ok(serde_json::json!({
            "tasks": [],
            "note": "Task listing not available - use task IDs directly"
        }))
    }
}

// ============================================================================
// Tripo API Types (strongly typed)
// ============================================================================

#[derive(Serialize)]
struct CreateTaskRequest<'a> {
    #[serde(rename = "type")]
    task_type: &'a str,
    prompt: &'a str,
    negative_prompt: &'a str,
    model_version: &'a str,
}

#[derive(Deserialize)]
struct TripoResponse<T> {
    code: i32,
    #[serde(default)]
    message: Option<String>,
    data: Option<T>,
}

#[derive(Deserialize)]
struct CreateTaskData {
    task_id: String,
}

#[derive(Deserialize)]
struct TaskStatusData {
    status: String,
    progress: Option<u8>,
    output: Option<TaskOutput>,
}

#[derive(Deserialize)]
struct TaskOutput {
    model: Option<String>,
    pbr_model: Option<String>,
    rendered_image: Option<String>,
}

/// Our internal task status representation
pub struct TaskStatus {
    pub status: String,
    pub progress: u8,
    pub model_url: Option<String>,
    pub thumbnail_url: Option<String>,
}
