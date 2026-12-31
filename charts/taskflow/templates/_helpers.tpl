{{/*
Names and labels shared by every template.
*/}}

{{/* The chart name: taskflow. */}}
{{- define "taskflow.name" -}}
{{- .Chart.Name | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Base name for every object. The course installs the release as "taskflow",
so the objects keep the Lab 8 names: taskflow, taskflow-postgres,
taskflow-config and taskflow-db.
*/}}
{{- define "taskflow.fullname" -}}
{{- if contains .Chart.Name .Release.Name }}
{{- .Release.Name | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- printf "%s-%s" .Release.Name .Chart.Name | trunc 63 | trimSuffix "-" }}
{{- end }}
{{- end }}

{{/* Labels on every object. */}}
{{- define "taskflow.labels" -}}
helm.sh/chart: {{ printf "%s-%s" .Chart.Name .Chart.Version }}
app.kubernetes.io/name: {{ include "taskflow.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/version: {{ .Values.image.tag | quote }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end }}

{{/* Selector labels of the web tier. Selectors cannot change after install. */}}
{{- define "taskflow.webSelectorLabels" -}}
app.kubernetes.io/name: {{ include "taskflow.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/component: web
{{- end }}

{{/* Selector labels of the database tier. */}}
{{- define "taskflow.databaseSelectorLabels" -}}
app.kubernetes.io/name: {{ include "taskflow.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/component: database
{{- end }}

{{/* The full image reference, for example ghcr.io/<github-user>/taskflow:1.1.0. */}}
{{- define "taskflow.image" -}}
{{- printf "%s:%s" .Values.image.repository .Values.image.tag }}
{{- end }}

{{/* The Secret that holds DB_PASSWORD. */}}
{{- define "taskflow.databaseSecret" -}}
{{- if .Values.database.existingSecret }}
{{- .Values.database.existingSecret }}
{{- else }}
{{- printf "%s-db" (include "taskflow.fullname" .) }}
{{- end }}
{{- end }}

{{/* The database host: the in-cluster PostgreSQL Service, or database.host. */}}
{{- define "taskflow.databaseHost" -}}
{{- if .Values.postgresql.enabled }}
{{- printf "%s-postgres" (include "taskflow.fullname" .) }}
{{- else }}
{{- required "database.host is required when postgresql.enabled is false" .Values.database.host }}
{{- end }}
{{- end }}
