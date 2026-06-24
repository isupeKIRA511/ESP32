"""initial schema

Revision ID: 20260616_0001
Revises:
Create Date: 2026-06-16
"""

from alembic import op
import sqlalchemy as sa

revision = "20260616_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "robots",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("robot_id", sa.String(length=80), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("mode", sa.String(length=40), nullable=False),
        sa.Column("battery_percent", sa.Integer(), nullable=True),
        sa.Column("battery_voltage", sa.Float(), nullable=True),
        sa.Column("esp32_status", sa.String(length=40), nullable=True),
        sa.Column("camera_status", sa.String(length=40), nullable=True),
        sa.Column("gps_status", sa.String(length=40), nullable=True),
        sa.Column("ai_status", sa.String(length=40), nullable=True),
        sa.Column("last_seen", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_robots_robot_id", "robots", ["robot_id"], unique=True)

    op.create_table(
        "telemetry",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("robot_id", sa.String(length=80), nullable=False),
        sa.Column("latitude", sa.Float(), nullable=True),
        sa.Column("longitude", sa.Float(), nullable=True),
        sa.Column("speed", sa.Float(), nullable=True),
        sa.Column("soil_temperature", sa.Float(), nullable=True),
        sa.Column("soil_moisture", sa.Float(), nullable=True),
        sa.Column("soil_humidity", sa.Float(), nullable=True),
        sa.Column("soil_ph", sa.Float(), nullable=True),
        sa.Column("obstacle_distance", sa.Float(), nullable=True),
        sa.Column("battery_percent", sa.Integer(), nullable=True),
        sa.Column("battery_voltage", sa.Float(), nullable=True),
        sa.Column("mode", sa.String(length=40), nullable=True),
        sa.Column("gps_status", sa.String(length=40), nullable=True),
        sa.Column("esp32_status", sa.String(length=40), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_telemetry_robot_id", "telemetry", ["robot_id"])
    op.create_index("ix_telemetry_created_at", "telemetry", ["created_at"])

    op.create_table(
        "images",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("robot_id", sa.String(length=80), nullable=False),
        sa.Column("image_path", sa.String(length=500), nullable=False),
        sa.Column("prediction_image_path", sa.String(length=500), nullable=True),
        sa.Column("original_filename", sa.String(length=255), nullable=True),
        sa.Column("latitude", sa.Float(), nullable=True),
        sa.Column("longitude", sa.Float(), nullable=True),
        sa.Column("source", sa.String(length=40), nullable=False),
        sa.Column("captured_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_images_robot_id", "images", ["robot_id"])
    op.create_index("ix_images_created_at", "images", ["created_at"])

    op.create_table(
        "detections",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("robot_id", sa.String(length=80), nullable=False),
        sa.Column("image_id", sa.Integer(), sa.ForeignKey("images.id"), nullable=True),
        sa.Column("raw_class_name", sa.String(length=120), nullable=True),
        sa.Column("category", sa.String(length=40), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=True),
        sa.Column("x1", sa.Float(), nullable=True),
        sa.Column("y1", sa.Float(), nullable=True),
        sa.Column("x2", sa.Float(), nullable=True),
        sa.Column("y2", sa.Float(), nullable=True),
        sa.Column("latitude", sa.Float(), nullable=True),
        sa.Column("longitude", sa.Float(), nullable=True),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("action", sa.String(length=120), nullable=True),
        sa.Column("crop_path", sa.String(length=500), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_detections_robot_id", "detections", ["robot_id"])
    op.create_index("ix_detections_image_id", "detections", ["image_id"])
    op.create_index("ix_detections_category", "detections", ["category"])
    op.create_index("ix_detections_created_at", "detections", ["created_at"])

    op.create_table(
        "alerts",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("robot_id", sa.String(length=80), nullable=False),
        sa.Column("detection_id", sa.Integer(), sa.ForeignKey("detections.id"), nullable=True),
        sa.Column("alert_type", sa.String(length=80), nullable=False),
        sa.Column("priority", sa.String(length=20), nullable=False),
        sa.Column("title", sa.String(length=160), nullable=False),
        sa.Column("message", sa.String(length=500), nullable=False),
        sa.Column("latitude", sa.Float(), nullable=True),
        sa.Column("longitude", sa.Float(), nullable=True),
        sa.Column("image_id", sa.Integer(), sa.ForeignKey("images.id"), nullable=True),
        sa.Column("is_resolved", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_alerts_robot_id", "alerts", ["robot_id"])
    op.create_index("ix_alerts_detection_id", "alerts", ["detection_id"])
    op.create_index("ix_alerts_image_id", "alerts", ["image_id"])
    op.create_index("ix_alerts_priority", "alerts", ["priority"])
    op.create_index("ix_alerts_is_resolved", "alerts", ["is_resolved"])
    op.create_index("ix_alerts_created_at", "alerts", ["created_at"])

    op.create_table(
        "disease_reports",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("detection_id", sa.Integer(), sa.ForeignKey("detections.id"), nullable=True),
        sa.Column("image_id", sa.Integer(), sa.ForeignKey("images.id"), nullable=True),
        sa.Column("possible_disease_name", sa.String(length=160), nullable=True),
        sa.Column("symptoms", sa.Text(), nullable=True),
        sa.Column("severity", sa.String(length=40), nullable=True),
        sa.Column("recommended_action", sa.Text(), nullable=True),
        sa.Column("external_confidence", sa.Float(), nullable=True),
        sa.Column("external_api_provider", sa.String(length=120), nullable=True),
        sa.Column("external_api_response_json", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_disease_reports_detection_id", "disease_reports", ["detection_id"])
    op.create_index("ix_disease_reports_image_id", "disease_reports", ["image_id"])
    op.create_index("ix_disease_reports_created_at", "disease_reports", ["created_at"])

    op.create_table(
        "robot_commands",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("robot_id", sa.String(length=80), nullable=False),
        sa.Column("command", sa.String(length=60), nullable=False),
        sa.Column("source", sa.String(length=40), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("executed_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_robot_commands_robot_id", "robot_commands", ["robot_id"])
    op.create_index("ix_robot_commands_command", "robot_commands", ["command"])
    op.create_index("ix_robot_commands_status", "robot_commands", ["status"])
    op.create_index("ix_robot_commands_created_at", "robot_commands", ["created_at"])

    op.create_table(
        "model_status",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("model_name", sa.String(length=120), nullable=False),
        sa.Column("model_path", sa.String(length=500), nullable=False),
        sa.Column("model_type", sa.String(length=40), nullable=False),
        sa.Column("loaded", sa.Boolean(), nullable=False),
        sa.Column("classes", sa.Text(), nullable=True),
        sa.Column("confidence_threshold", sa.Float(), nullable=False),
        sa.Column("last_inference_ms", sa.Float(), nullable=True),
        sa.Column("last_error", sa.Text(), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "weekly_statistics",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("robot_id", sa.String(length=80), nullable=False),
        sa.Column("day", sa.String(length=20), nullable=False),
        sa.Column("healthy", sa.Integer(), nullable=False),
        sa.Column("disease", sa.Integer(), nullable=False),
        sa.Column("weed", sa.Integer(), nullable=False),
        sa.Column("insect", sa.Integer(), nullable=False),
        sa.Column("rodent", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_weekly_statistics_robot_id", "weekly_statistics", ["robot_id"])


def downgrade() -> None:
    op.drop_index("ix_weekly_statistics_robot_id", table_name="weekly_statistics")
    op.drop_table("weekly_statistics")
    op.drop_table("model_status")
    op.drop_index("ix_robot_commands_created_at", table_name="robot_commands")
    op.drop_index("ix_robot_commands_status", table_name="robot_commands")
    op.drop_index("ix_robot_commands_command", table_name="robot_commands")
    op.drop_index("ix_robot_commands_robot_id", table_name="robot_commands")
    op.drop_table("robot_commands")
    op.drop_index("ix_disease_reports_created_at", table_name="disease_reports")
    op.drop_index("ix_disease_reports_image_id", table_name="disease_reports")
    op.drop_index("ix_disease_reports_detection_id", table_name="disease_reports")
    op.drop_table("disease_reports")
    op.drop_index("ix_alerts_created_at", table_name="alerts")
    op.drop_index("ix_alerts_is_resolved", table_name="alerts")
    op.drop_index("ix_alerts_priority", table_name="alerts")
    op.drop_index("ix_alerts_image_id", table_name="alerts")
    op.drop_index("ix_alerts_detection_id", table_name="alerts")
    op.drop_index("ix_alerts_robot_id", table_name="alerts")
    op.drop_table("alerts")
    op.drop_index("ix_detections_created_at", table_name="detections")
    op.drop_index("ix_detections_category", table_name="detections")
    op.drop_index("ix_detections_image_id", table_name="detections")
    op.drop_index("ix_detections_robot_id", table_name="detections")
    op.drop_table("detections")
    op.drop_index("ix_images_created_at", table_name="images")
    op.drop_index("ix_images_robot_id", table_name="images")
    op.drop_table("images")
    op.drop_index("ix_telemetry_created_at", table_name="telemetry")
    op.drop_index("ix_telemetry_robot_id", table_name="telemetry")
    op.drop_table("telemetry")
    op.drop_index("ix_robots_robot_id", table_name="robots")
    op.drop_table("robots")

