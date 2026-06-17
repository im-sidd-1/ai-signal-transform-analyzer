import os
import io
import tempfile
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak
from reportlab.lib.units import inch

import plotly.io as pio


def _save_fig_temp_png(fig, prefix="fig"):
    """Save a Plotly figure to a temporary PNG file and return the filename."""
    if fig is None:
        return None

    try:
        png_bytes = pio.to_image(fig, format="png", engine="kaleido")
    except Exception:
        return None

    tmp = tempfile.NamedTemporaryFile(prefix=prefix, suffix=".png", delete=False)
    try:
        tmp.write(png_bytes)
        tmp.flush()
        tmp.close()
        return tmp.name
    except Exception:
        try:
            os.unlink(tmp.name)
        except Exception:
            pass
        return None


def generate_pdf(report_data):
    """
    Generate a PDF report and return bytes.

    report_data: dict with keys:
      - project_name
      - datetime (str)
      - input_expr (str)
      - laplace_expr (str or LaTeX)
      - fourier_expr (str or LaTeX)
      - poles (list)
      - zeros (list)
      - figs: dict with keys 'signal', 'mag', 'phase', 'pz' containing Plotly figs or None

    Returns: bytes of the generated PDF
    """
    tmp_files = []
    try:
        # Save figures to temporary PNG files
        figs = report_data.get("figs", {})
        signal_png = _save_fig_temp_png(figs.get("signal"))
        mag_png = _save_fig_temp_png(figs.get("mag"))
        phase_png = _save_fig_temp_png(figs.get("phase"))
        pz_png = _save_fig_temp_png(figs.get("pz"))

        for p in (signal_png, mag_png, phase_png, pz_png):
            if p:
                tmp_files.append(p)

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        styles = getSampleStyleSheet()
        elements = []

        # Header
        elements.append(Paragraph(report_data.get("project_name", "Analysis Report"), styles["Title"]))
        elements.append(Spacer(1, 12))
        elements.append(Paragraph(f"Generated: {report_data.get('datetime', datetime.now().isoformat())}", styles["Normal"]))
        elements.append(Spacer(1, 12))

        # Signal Info
        elements.append(Paragraph("Signal Information", styles["Heading2"]))
        elements.append(Paragraph(f"Input function: {report_data.get('input_expr', 'N/A')}", styles["Normal"]))
        elements.append(Spacer(1, 12))

        # Transforms
        elements.append(Paragraph("Transform Results", styles["Heading2"]))
        laplace_text = report_data.get("laplace_expr")
        fourier_text = report_data.get("fourier_expr")
        elements.append(Paragraph("Laplace Transform:", styles["Heading3"]))
        elements.append(Paragraph(str(laplace_text) if laplace_text is not None else "N/A", styles["Normal"]))
        elements.append(Spacer(1, 6))
        elements.append(Paragraph("Fourier Transform:", styles["Heading3"]))
        elements.append(Paragraph(str(fourier_text) if fourier_text is not None else "N/A", styles["Normal"]))
        elements.append(PageBreak())

        # Pole-Zero
        elements.append(Paragraph("Pole-Zero Analysis", styles["Heading2"]))
        poles = report_data.get("poles", []) or []
        zeros = report_data.get("zeros", []) or []
        elements.append(Paragraph("Poles:", styles["Heading3"]))
        if poles:
            for p in poles:
                elements.append(Paragraph(str(p), styles["Normal"]))
        else:
            elements.append(Paragraph("No poles found.", styles["Normal"]))
        elements.append(Spacer(1, 6))
        elements.append(Paragraph("Zeros:", styles["Heading3"]))
        if zeros:
            for z in zeros:
                elements.append(Paragraph(str(z), styles["Normal"]))
        else:
            elements.append(Paragraph("No zeros found.", styles["Normal"]))
        elements.append(Spacer(1, 12))

        # Visualizations
        elements.append(Paragraph("Visualizations", styles["Heading2"]))

        def _add_image(path, caption=None):
            if not path:
                elements.append(Paragraph(caption + " not available.", styles["Normal"]))
                elements.append(Spacer(1, 12))
                return
            try:
                img = Image(path)
                img._restrictSize(6.5 * inch, 6.5 * inch)
                elements.append(img)
                if caption:
                    elements.append(Paragraph(caption, styles["Italic"]))
                elements.append(Spacer(1, 12))
            except Exception:
                elements.append(Paragraph(f"Failed to include image: {caption}", styles["Normal"]))
                elements.append(Spacer(1, 12))

        _add_image(signal_png, "Original Signal")
        _add_image(mag_png, "FFT Magnitude Spectrum")
        _add_image(phase_png, "FFT Phase Spectrum")
        _add_image(pz_png, "Pole-Zero Plot")

        doc.build(elements)
        pdf_bytes = buffer.getvalue()
        buffer.close()

        return pdf_bytes

    finally:
        # Clean up temporary files
        for f in tmp_files:
            try:
                os.unlink(f)
            except Exception:
                pass
