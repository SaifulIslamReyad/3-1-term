import matplotlib.pyplot as plt
import numpy as np
from collections import deque


def second_chance_page_replacement():
    n_pages = int(input("Enter number of pages to be referenced: "))
    page_sequence = []
    print("Enter page sequence:")
    for i in range(n_pages):
        page = int(input(f"Page {i+1}: "))
        page_sequence.append(page)

    n_frames = int(input("Enter number of frames: "))

    frames = [-1] * n_frames  # -1 indicates empty frame
    reference_bits = [0] * n_frames  # Reference bits for each frame
    queue = deque()  # To maintain FIFO order
    page_faults = 0
    frame_history = []
    fault_status = []
    ref_bit_history = []
    fault_frame_index = []  # Track which frame had the page fault

    # Get initial reference bit status if frames are pre-loaded
    print("\nEnter initial reference bit status for frames (if any are pre-loaded):")
    for i in range(n_frames):
        if frames[i] != -1:
            ref_bit = int(input(f"Reference bit for frame {i+1} (0 or 1): "))
            reference_bits[i] = ref_bit

    for page in page_sequence:
        # Check if page is already in frame
        if page in frames:
            # Set reference bit to 1 for the found page
            page_index = frames.index(page)
            reference_bits[page_index] = 1
            frame_history.append(frames.copy())
            fault_status.append(False)
            ref_bit_history.append(reference_bits.copy())
            fault_frame_index.append(-1)  # No fault
        else:
            page_faults += 1
            fault_status.append(True)

            # If there's an empty frame
            if -1 in frames:
                empty_index = frames.index(-1)
                frames[empty_index] = page
                reference_bits[empty_index] = 1
                queue.append(empty_index)
                fault_frame_index.append(empty_index)
            else:
                # Find a victim using second chance algorithm
                while True:
                    oldest_frame_index = queue.popleft()
                    if reference_bits[oldest_frame_index] == 0:
                        # Found victim
                        frames[oldest_frame_index] = page
                        reference_bits[oldest_frame_index] = 1
                        queue.append(oldest_frame_index)
                        fault_frame_index.append(oldest_frame_index)
                        break
                    else:
                        # Give second chance - clear reference bit and move to end
                        reference_bits[oldest_frame_index] = 0
                        queue.append(oldest_frame_index)

            frame_history.append(frames.copy())
            ref_bit_history.append(reference_bits.copy())

    return (
        page_sequence,
        frame_history,
        fault_status,
        page_faults,
        n_frames,
        ref_bit_history,
        fault_frame_index,
    )


def display_graphical_representation(
    page_sequence,
    frame_history,
    fault_status,
    page_faults,
    n_frames,
    ref_bit_history,
    fault_frame_index,
):
    print("\nSecond Chance Page Replacement Algorithm")
    print("=" * 70)

    # Text representation
    print(f"{'Page':<6}", end="")
    for i in range(n_frames):
        print(f"F{i+1}:<4", end="")
    print("  ", end="")
    for i in range(n_frames):
        print(f"R{i+1}:<3", end="")
    print("  Fault")
    print("-" * (6 + n_frames * 8 + n_frames * 4 + 8))

    for i, (page, frames, is_fault, ref_bits) in enumerate(
        zip(page_sequence, frame_history, fault_status, ref_bit_history)
    ):
        print(f"{page:<6}", end="")
        for frame in frames:
            if frame == -1:
                print(f"{'--':<6}", end="")
            else:
                print(f"{frame:<6}", end="")
        print("  ", end="")
        for ref_bit in ref_bits:
            print(f"{ref_bit:<4}", end="")
        print(f"  {'Yes' if is_fault else 'No'}")

    print(f"\nTotal Page Faults: {page_faults}")
    print(f"Page Fault Rate: {page_faults/len(page_sequence)*100:.2f}%")

    # Graphical representation using matplotlib
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))

    # Create a matrix for frame visualization
    matrix = np.full((n_frames, len(page_sequence)), -1)
    for i, frames in enumerate(frame_history):
        for j, frame in enumerate(frames):
            if frame != -1:
                matrix[j][i] = frame

    # Create color map
    unique_pages = list(set(page_sequence))
    colors = plt.cm.Set3(np.linspace(0, 1, len(unique_pages)))
    color_map = {page: colors[i] for i, page in enumerate(unique_pages)}
    color_map[-1] = "white"  # Empty frames

    # Plot the frames
    for i in range(n_frames):
        for j in range(len(page_sequence)):
            page_val = matrix[i][j]
            color = color_map[page_val] if page_val != -1 else "lightgray"

            # Check if this specific cell had a page fault
            is_fault_cell = fault_status[j] and fault_frame_index[j] == i
            edge_color = "red" if is_fault_cell else "black"
            edge_width = 3 if is_fault_cell else 1

            rect = plt.Rectangle(
                (j, n_frames - i - 1),
                1,
                1,
                facecolor=color,
                edgecolor=edge_color,
                linewidth=edge_width,
            )
            ax1.add_patch(rect)
            if page_val != -1:
                ax1.text(
                    j + 0.5,
                    n_frames - i - 0.5,
                    str(page_val),
                    ha="center",
                    va="center",
                    fontweight="bold",
                )

    # Mark page faults

    ax1.set_xlim(0, len(page_sequence))
    ax1.set_ylim(0, n_frames)
    ax1.set_xlabel("Page Reference Sequence")
    ax1.set_ylabel("Frame Number")
    ax1.set_title(f"Second Chance Page Replacement - Frame Status")

    # Add page sequence labels
    ax1.set_xticks(np.arange(len(page_sequence)) + 0.5)
    ax1.set_xticklabels(page_sequence)
    ax1.set_yticks(np.arange(n_frames) + 0.5)
    ax1.set_yticklabels([f"Frame {n_frames-i}" for i in range(n_frames)])

    # Plot reference bits
    ref_matrix = np.array(ref_bit_history).T
    for i in range(n_frames):
        for j in range(len(page_sequence)):
            ref_bit = ref_matrix[i][j]
            color = "lightgreen" if ref_bit == 1 else "lightcoral"
            rect = plt.Rectangle(
                (j, n_frames - i - 1),
                1,
                1,
                facecolor=color,
                edgecolor="black",
                linewidth=1,
            )
            ax2.add_patch(rect)
            ax2.text(
                j + 0.5,
                n_frames - i - 0.5,
                str(ref_bit),
                ha="center",
                va="center",
                fontweight="bold",
            )

    ax2.set_xlim(0, len(page_sequence))
    ax2.set_ylim(0, n_frames)
    ax2.set_xlabel("Page Reference Sequence")
    ax2.set_ylabel("Frame Number")
    ax2.set_title(
        f"Reference Bits Status (Green=1, Red=0)\nPage Faults: {page_faults}/{len(page_sequence)}"
    )

    # Add page sequence labels
    ax2.set_xticks(np.arange(len(page_sequence)) + 0.5)
    ax2.set_xticklabels(page_sequence)
    ax2.set_yticks(np.arange(n_frames) + 0.5)
    ax2.set_yticklabels([f"Frame {n_frames-i}" for i in range(n_frames)])

    # Add legend
    fault_patch = plt.Rectangle(
        (0, 0),
        1,
        1,
        facecolor="none",
        edgecolor="red",
        linewidth=3,
        label="Page Fault Cell",
    )
    ax1.legend(handles=[fault_patch], loc="upper right")

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    (
        page_sequence,
        frame_history,
        fault_status,
        page_faults,
        n_frames,
        ref_bit_history,
        fault_frame_index,
    ) = second_chance_page_replacement()
    display_graphical_representation(
        page_sequence,
        frame_history,
        fault_status,
        page_faults,
        n_frames,
        ref_bit_history,
        fault_frame_index,
    )
