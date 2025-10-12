import matplotlib.pyplot as plt
import numpy as np


def optimal_page_replacement():
    n_pages = int(input("Enter number of pages to be referenced: "))
    page_sequence = []
    print("Enter page sequence:")
    for i in range(n_pages):
        page = int(input(f"Page {i+1}: "))
        page_sequence.append(page)

    n_frames = int(input("Enter number of frames: "))

    frames = [-1] * n_frames  # -1 indicates empty frame
    page_faults = 0
    frame_history = []
    fault_status = []
    fault_frame_index = []  # Track which frame had the page fault

    for i, page in enumerate(page_sequence):
        # Check if page is already in frame
        if page in frames:
            frame_history.append(frames.copy())
            fault_status.append(False)
            fault_frame_index.append(-1)  # No fault
        else:
            page_faults += 1
            fault_status.append(True)

            # If there's an empty frame
            if -1 in frames:
                empty_index = frames.index(-1)
                frames[empty_index] = page
                fault_frame_index.append(empty_index)
            else:
                # Find the page that will be used farthest in future
                farthest_index = -1
                farthest_distance = (
                    -1
                )  # how far in the future that page will be used again

                for j in range(n_frames):
                    distance = float("inf")
                    for k in range(i + 1, n_pages):
                        if page_sequence[k] == frames[j]:
                            distance = k
                            break

                    if distance > farthest_distance:
                        farthest_distance = distance
                        farthest_index = j

                frames[farthest_index] = page
                fault_frame_index.append(farthest_index)

            frame_history.append(frames.copy())

    return (
        page_sequence,
        frame_history,
        fault_status,
        page_faults,
        n_frames,
        fault_frame_index,
    )


def display_graphical_representation(
    page_sequence, frame_history, fault_status, page_faults, n_frames, fault_frame_index
):
    print("\nOptimal Page Replacement Algorithm")
    print("=" * 50)

    # Text representation
    print(f"{'Page':<6}", end="")
    for i in range(n_frames):
        print(f"Frame{i+1:<3}", end="")
    print("  Fault")
    print("-" * (6 + n_frames * 6 + 8))

    for i, (page, frames, is_fault) in enumerate(
        zip(page_sequence, frame_history, fault_status)
    ):
        print(f"{page:<6}", end="")
        for frame in frames:
            if frame == -1:
                print(f"{'--':<6}", end="")
            else:
                print(f"{frame:<6}", end="")
        print(f"  {'Yes' if is_fault else 'No'}")

    print(f"\nTotal Page Faults: {page_faults}")
    print(f"Page Fault Rate: {page_faults/len(page_sequence)*100:.2f}%")

    # Graphical representation using matplotlib
    fig, ax = plt.subplots(figsize=(12, 6))

    # Create a matrix for visualization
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
            ax.add_patch(rect)
            if page_val != -1:
                ax.text(
                    j + 0.5,
                    n_frames - i - 0.5,
                    str(page_val),
                    ha="center",
                    va="center",
                    fontweight="bold",
                )

    ax.set_xlim(0, len(page_sequence))
    ax.set_ylim(0, n_frames)
    ax.set_xlabel("Page Reference Sequence")
    ax.set_ylabel("Frame Number")
    ax.set_title(
        f"Optimal Page Replacement Algorithm\nPage Faults: {page_faults}/{len(page_sequence)}"
    )

    # Add page sequence labels
    ax.set_xticks(np.arange(len(page_sequence)) + 0.5)
    ax.set_xticklabels(page_sequence)
    ax.set_yticks(np.arange(n_frames) + 0.5)
    ax.set_yticklabels([f"Frame {n_frames-i}" for i in range(n_frames)])

    # Add legend for page faults
    fault_patch = plt.Rectangle(
        (0, 0),
        1,
        1,
        facecolor="none",
        edgecolor="red",
        linewidth=3,
        label="Page Fault Cell",
    )
    ax.legend(handles=[fault_patch], loc="upper right")

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    (
        page_sequence,
        frame_history,
        fault_status,
        page_faults,
        n_frames,
        fault_frame_index,
    ) = optimal_page_replacement()
    display_graphical_representation(
        page_sequence,
        frame_history,
        fault_status,
        page_faults,
        n_frames,
        fault_frame_index,
    )
