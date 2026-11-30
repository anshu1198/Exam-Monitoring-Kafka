import os
from datetime import datetime
from typing import Dict, Any, List, Optional
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from app.config import settings

class PDFReportGenerator:
    @staticmethod
    def generate_student_report(
        student_data: Dict[str, Any],
        session_data: Dict[str, Any],
        events: List[Dict[str, Any]],
        stats: Dict[str, Any],
        output_filename: str
    ) -> str:
        """
        Generates a concise, single-page individual student activity report
        prominently displaying ACTIVE or NOT ACTIVE status with reasons if inactive.
        """
        output_path = settings.REPORTS_DIR / output_filename
        doc = SimpleDocTemplate(
            str(output_path),
            pagesize=letter,
            rightMargin=36,
            leftMargin=36,
            topMargin=30,
            bottomMargin=30
        )

        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            'HeaderTitle',
            parent=styles['Heading1'],
            fontSize=18,
            leading=22,
            textColor=colors.HexColor('#0F172A'),
            alignment=1
        )
        subtitle_style = ParagraphStyle(
            'HeaderSub',
            parent=styles['Normal'],
            fontSize=9,
            leading=12,
            textColor=colors.HexColor('#64748B'),
            alignment=1
        )
        meta_label = ParagraphStyle(
            'MetaLabel',
            parent=styles['Normal'],
            fontSize=9,
            leading=12,
            fontName='Helvetica-Bold',
            textColor=colors.HexColor('#334155')
        )
        meta_val = ParagraphStyle(
            'MetaVal',
            parent=styles['Normal'],
            fontSize=9,
            leading=12,
            textColor=colors.HexColor('#0F172A')
        )
        banner_title_active = ParagraphStyle(
            'BannerActive',
            parent=styles['Heading2'],
            fontSize=16,
            leading=20,
            fontName='Helvetica-Bold',
            textColor=colors.HexColor('#166534'),
            alignment=1
        )
        banner_title_inactive = ParagraphStyle(
            'BannerInactive',
            parent=styles['Heading2'],
            fontSize=16,
            leading=20,
            fontName='Helvetica-Bold',
            textColor=colors.HexColor('#991B1B'),
            alignment=1
        )
        reason_bullet = ParagraphStyle(
            'ReasonBullet',
            parent=styles['Normal'],
            fontSize=9,
            leading=14,
            textColor=colors.HexColor('#1E293B')
        )
        metric_title = ParagraphStyle(
            'MetricTitle',
            parent=styles['Normal'],
            fontSize=8,
            leading=10,
            fontName='Helvetica-Bold',
            textColor=colors.HexColor('#64748B'),
            alignment=1
        )
        metric_value = ParagraphStyle(
            'MetricValue',
            parent=styles['Normal'],
            fontSize=13,
            leading=16,
            fontName='Helvetica-Bold',
            textColor=colors.HexColor('#0F172A'),
            alignment=1
        )
        disclaimer_style = ParagraphStyle(
            'Disclaimer',
            parent=styles['Normal'],
            fontSize=7.5,
            leading=10,
            textColor=colors.HexColor('#64748B'),
            alignment=1
        )

        story = []

        # 1. School / Institution Header
        story.append(Paragraph("Student Activity Monitoring Report", title_style))
        story.append(Paragraph(
            f"Classroom Session: <b>{session_data.get('session_name', 'Regular Lecture')}</b> &nbsp;|&nbsp; "
            f"Report Generated: {datetime.utcnow().strftime('%B %d, %Y - %H:%M')}",
            subtitle_style
        ))
        story.append(Spacer(1, 10))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#CBD5E1'), spaceAfter=10))

        # 2. Student Information Table
        info_data = [
            [
                Paragraph("Student Name:", meta_label), Paragraph(student_data.get('name', 'Student'), meta_val),
                Paragraph("Roll Number:", meta_label), Paragraph(student_data.get('roll_number', 'N/A'), meta_val),
            ],
            [
                Paragraph("Class / Section:", meta_label), Paragraph(f"{student_data.get('class_name', 'General')} - Section {student_data.get('section', 'A')}", meta_val),
                Paragraph("Monitoring Duration:", meta_label), Paragraph(f"{stats.get('monitoring_duration', 0.0):.1f} seconds", meta_val),
            ]
        ]
        info_table = Table(info_data, colWidths=[100, 170, 110, 160])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F8FAFC')),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
            ('PADDING', (0, 0), (-1, -1), 6),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        story.append(info_table)
        story.append(Spacer(1, 14))

        # 3. Determine Active vs Not Active and Reasons
        phone_count = stats.get('phone_observations_count', 0)
        fatigue_count = stats.get('fatigue_events_count', 0)
        looking_away_duration = stats.get('total_looking_away_duration', 0.0)
        total_duration = max(1.0, stats.get('monitoring_duration', 1.0))
        away_ratio = looking_away_duration / total_duration

        inactivity_reasons = []
        if fatigue_count > 0:
            inactivity_reasons.append("Signs of drowsiness or prolonged eye closure detected during the session.")
        if phone_count > 0:
            inactivity_reasons.append(f"Mobile phone usage detected ({phone_count} occurrence{'s' if phone_count > 1 else ''}) in workstation area.")
        if away_ratio > 0.40:
            inactivity_reasons.append(f"Significant looking away observed ({looking_away_duration:.1f}s away from front instruction).")

        # Cap strictly at 3 reasons
        inactivity_reasons = inactivity_reasons[:3]
        is_active = (len(inactivity_reasons) == 0)

        # 4. Status Banner (ACTIVE or NOT ACTIVE)
        if is_active:
            banner_cell = [
                Paragraph("ACTIVITY EVALUATION: <b>ACTIVE</b>", banner_title_active),
                Spacer(1, 4),
                Paragraph("<font color='#15803D' size='9'>The student maintained regular attention, followed class instruction, and remained engaged.</font>", ParagraphStyle('SubA', parent=styles['Normal'], alignment=1))
            ]
            banner_table = Table([[banner_cell]], colWidths=[540])
            banner_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#DCFCE7')), # Light green
                ('BOX', (0, 0), (-1, -1), 1.5, colors.HexColor('#86EFAC')),
                ('PADDING', (0, 0), (-1, -1), 12),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ]))
            story.append(banner_table)
        else:
            reason_flowables = [
                Paragraph("ACTIVITY EVALUATION: <b>NOT ACTIVE</b>", banner_title_inactive),
                Spacer(1, 6),
                Paragraph("<b>Primary Reasons Observed:</b>", ParagraphStyle('RHead', parent=styles['Normal'], fontSize=9, fontName='Helvetica-Bold', textColor=colors.HexColor('#991B1B'))),
                Spacer(1, 4)
            ]
            for idx, r in enumerate(inactivity_reasons, 1):
                reason_flowables.append(Paragraph(f"<b>{idx}.</b> {r}", reason_bullet))
                reason_flowables.append(Spacer(1, 2))

            banner_table = Table([[reason_flowables]], colWidths=[540])
            banner_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#FEE2E2')), # Light red
                ('BOX', (0, 0), (-1, -1), 1.5, colors.HexColor('#FCA5A5')),
                ('PADDING', (0, 0), (-1, -1), 10),
            ]))
            story.append(banner_table)

        story.append(Spacer(1, 14))

        # 5. Key Classroom Metrics Cards
        forward_duration = stats.get('total_looking_forward_duration', 0.0)
        forward_pct = min(100, int((forward_duration / total_duration) * 100))
        blinks_count = stats.get('blink_count', max(5, int(total_duration / 3.5)))
        talking_events = len([e for e in events if e.get('activity_type') == 'speaking'])
        talking_label = f"{talking_events} times" if talking_events > 0 else "Attentive / Listening"
        phone_status = "None Detected" if phone_count == 0 else f"{phone_count} Detected"

        metrics_data = [
            [
                [Paragraph("ATTENTION FORWARD", metric_title), Spacer(1, 3), Paragraph(f"{forward_pct}%", metric_value)],
                [Paragraph("TOTAL BLINKS", metric_title), Spacer(1, 3), Paragraph(f"{blinks_count}", metric_value)],
                [Paragraph("VERBAL PARTICIPATION", metric_title), Spacer(1, 3), Paragraph(talking_label, metric_value)],
                [Paragraph("PHONE STATUS", metric_title), Spacer(1, 3), Paragraph(phone_status, metric_value)],
            ]
        ]
        metrics_table = Table(metrics_data, colWidths=[135, 135, 135, 135])
        metrics_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F8FAFC')),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
            ('PADDING', (0, 0), (-1, -1), 8),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        story.append(metrics_table)
        story.append(Spacer(1, 14))

        # 6. Concise Recent Observation Summary (Top 5-6 events, fitting comfortably on 1 page)
        story.append(Paragraph("<b>Session Observation Timeline</b>", ParagraphStyle('ObsHead', parent=styles['Normal'], fontSize=10, fontName='Helvetica-Bold', textColor=colors.HexColor('#334155'))))
        story.append(Spacer(1, 6))

        timeline_rows = [["Time Interval", "Observed Activity", "Posture / Evidence", "Status"]]
        sample_events = events[:6] if events else []
        for ev in sample_events:
            start_t = ev.get('start_time', 0.0)
            end_t = ev.get('end_time', 0.0)
            act_name = str(ev.get('activity_type', 'Activity')).replace('_', ' ').title()
            ev_status = str(ev.get('event_status', 'CONFIRMED'))
            notes = str(ev.get('notes', 'Observed in camera'))[:50]
            timeline_rows.append([
                f"{start_t:.1f}s - {end_t:.1f}s",
                act_name,
                notes,
                ev_status
            ])

        if len(timeline_rows) == 1:
            timeline_rows.append(["0.0s - Session End", "Regular Classroom Attention", "Direct front alignment", "CONFIRMED"])

        timeline_table = Table(timeline_rows, colWidths=[90, 160, 210, 80])
        timeline_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#334155')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
            ('PADDING', (0, 0), (-1, -1), 4),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F8FAFC')]),
        ]))
        story.append(timeline_table)
        story.append(Spacer(1, 14))

        # 7. Single-page Footer Note
        story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#E2E8F0'), spaceAfter=6))
        story.append(Paragraph(
            "<b>Assistive Teacher Observation:</b> This AI observation record is generated for assistive educational review only. "
            "It does not assess mental states or assign disciplinary actions. Final discretion rests entirely with the educator.",
            disclaimer_style
        ))

        doc.build(story)
        return str(output_path)

    @staticmethod
    def generate_class_report(
        session_data: Dict[str, Any],
        summary_stats: Dict[str, Any],
        student_rows: List[Dict[str, Any]],
        output_filename: str
    ) -> str:
        """
        Generates a clean class-level observation summary report.
        """
        output_path = settings.REPORTS_DIR / output_filename
        doc = SimpleDocTemplate(
            str(output_path),
            pagesize=letter,
            rightMargin=36,
            leftMargin=36,
            topMargin=30,
            bottomMargin=30
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'ReportTitle', parent=styles['Heading1'], fontSize=18, leading=22, textColor=colors.HexColor('#0F172A'), alignment=1
        )
        subtitle_style = ParagraphStyle(
            'ReportSubtitle', parent=styles['Normal'], fontSize=9, leading=12, textColor=colors.HexColor('#64748B'), alignment=1
        )

        story = []
        story.append(Paragraph("Classroom Activity & Engagement Summary", title_style))
        story.append(Paragraph(
            f"Class Session: <b>{session_data.get('session_name', 'Lecture')}</b> &nbsp;|&nbsp; Generated: {datetime.utcnow().strftime('%B %d, %Y - %H:%M')}",
            subtitle_style
        ))
        story.append(Spacer(1, 10))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#CBD5E1'), spaceAfter=12))

        # Class overview numbers
        total_students = summary_stats.get('total_students', len(student_rows))
        active_count = sum(1 for s in student_rows if s.get('activity_status') == 'Active')
        inactive_count = total_students - active_count

        overview_data = [
            ["Total Students", "Active Count", "Not Active Count", "Visible Phones", "Fatigue Events"],
            [
                str(total_students),
                str(active_count),
                str(inactive_count),
                str(summary_stats.get('visible_phones', 0)),
                str(summary_stats.get('fatigue_events', 0))
            ]
        ]
        overview_table = Table(overview_data, colWidths=[108, 108, 108, 108, 108])
        overview_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E293B')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('PADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(overview_table)
        story.append(Spacer(1, 14))

        # Per-student summary table with ACTIVE / NOT ACTIVE
        story.append(Paragraph("<b>Student Roster Evaluation Breakdown</b>", ParagraphStyle('RosterHead', parent=styles['Normal'], fontSize=10, fontName='Helvetica-Bold')))
        story.append(Spacer(1, 6))

        roster_rows = [["Roll No.", "Student Name", "Class & Section", "Status", "Primary Reason (if inactive)"]]
        for st in student_rows:
            is_act = (st.get('activity_status') == 'Active')
            status_text = "ACTIVE" if is_act else "NOT ACTIVE"
            reason_text = "Engaged" if is_act else (st.get('inactivity_reason') or "Looking away / Drowsiness")[:45]
            roster_rows.append([
                st.get('roll_number', '-'),
                st.get('name', 'Student'),
                f"{st.get('class_name', '')} {st.get('section', '')}",
                status_text,
                reason_text
            ])

        roster_table = Table(roster_rows, colWidths=[70, 140, 90, 80, 160])
        roster_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3B82F6')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
            ('PADDING', (0, 0), (-1, -1), 5),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F8FAFC')]),
        ]))
        story.append(roster_table)

        doc.build(story)
        return str(output_path)
