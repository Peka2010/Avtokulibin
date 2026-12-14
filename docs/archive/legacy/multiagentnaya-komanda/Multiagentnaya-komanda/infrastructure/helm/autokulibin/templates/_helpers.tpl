{{- /*
AutoKulibin Helm Chart — Helpers
*/ -}}

{{/*
Expand the name of the chart.
*/}}
{{- define "autokulibin.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Create a default fully qualified app name.
*/}}
{{- define "autokulibin.fullname" -}}
{{- if .Values.fullnameOverride }}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- $name := default .Chart.Name .Values.nameOverride }}
{{- if contains $name .Release.Name }}
{{- .Release.Name | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- printf "%s-%s" .Release.Name $name | trunc 63 | trimSuffix "-" }}
{{- end }}
{{- end }}
{{- end }}

{{/*
Common labels
*/}}
{{- define "autokulibin.labels" -}}
helm.sh/chart: {{ include "autokulibin.name" . }}-{{ .Chart.Version }}
{{ include "autokulibin.selectorLabels" . }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end }}

{{/*
Selector labels
*/}}
{{- define "autokulibin.selectorLabels" -}}
app.kubernetes.io/name: {{ include "autokulibin.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end }}

{{/*
Create the name of the service account to use
*/}}
{{- define "autokulibin.serviceAccountName" -}}
{{- if .Values.serviceAccount.create }}
{{- default (include "autokulibin.fullname" .) .Values.serviceAccount.name }}
{{- else }}
{{- default "default" .Values.serviceAccount.name }}
{{- end }}
{{- end }}

{{/*
Deployment template helper
*/}}
{{- define "autokulibin.deployment" -}}
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ include "autokulibin.fullname" . }}
  labels:
    {{- include "autokulibin.labels" . | nindent 4 }}
spec:
  {{- if not .Values.autoscaling.enabled }}
  replicas: {{ .Values.replicaCount }}
  {{- end }}
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 25%
      maxUnavailable: 25%
  selector:
    matchLabels:
      {{- include "autokulibin.selectorLabels" . | nindent 6 }}
  template:
    metadata:
      labels:
        {{- include "autokulibin.selectorLabels" . | nindent 8 }}
      annotations:
        prometheus.io/scrape: "true"
        prometheus.io/port: "8000"
        prometheus.io/path: "/metrics"
    spec:
      {{- with .Values.securityContext }}
      securityContext:
        {{- toYaml . | nindent 8 }}
      {{- end }}
      serviceAccountName: {{ include "autokulibin.serviceAccountName" . }}
      containers:
        - name: {{ include "autokulibin.name" . }}
          image: "{{ .Values.image.repository }}:{{ .Values.image.tag | default .Chart.AppVersion }}"
          imagePullPolicy: {{ .Values.image.pullPolicy }}
          ports:
            - name: http
              containerPort: 8000
              protocol: TCP
          {{- with .Values.livenessProbe }}
          livenessProbe:
            {{- toYaml . | nindent 12 }}
          {{- end }}
          {{- with .Values.readinessProbe }}
          readinessProbe:
            {{- toYaml . | nindent 12 }}
          {{- end }}
          env:
            {{- range $key, $value := .Values.env }}
            - name: {{ $key }}
              value: {{ $value | quote }}
            {{- end }}
            - name: GIGACHAT_MOCK
              value: {{ .Values.env.GIGACHAT_MOCK | default "true" | quote }}
          envFrom:
            - configMapRef:
                name: {{ include "autokulibin.fullname" . }}-config
            {{- if .Values.secrets.gigachatCredentials }}
            - secretRef:
                name: {{ include "autokulibin.fullname" . }}-secrets
            {{- end }}
          {{- with .Values.containerSecurityContext }}
          securityContext:
            {{- toYaml . | nindent 12 }}
          {{- end }}
          resources:
            {{- toYaml .Values.resources | nindent 12 }}
      {{- with .Values.imagePullSecrets }}
      imagePullSecrets:
        {{- toYaml . | nindent 8 }}
      {{- end }}
{{- end }}

{{/*
Service template helper
*/}}
{{- define "autokulibin.service" -}}
apiVersion: v1
kind: Service
metadata:
  name: {{ include "autokulibin.fullname" . }}
  labels:
    {{- include "autokulibin.labels" . | nindent 4 }}
spec:
  type: ClusterIP
  ports:
    - port: 80
      targetPort: http
      protocol: TCP
      name: http
  selector:
    {{- include "autokulibin.selectorLabels" . | nindent 4 }}
{{- end }}
{{- end }}
